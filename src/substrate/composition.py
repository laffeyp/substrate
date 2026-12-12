# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Composition — an inner run inside a Producer, as against a sibling record linked by a
parent pointer (technical §20; kernel "composes with itself"; F-COMP-1..3; conformance check 7).

An embedded substrate is a Producer whose factory constructs an INNER `Runtime` at its own
record root and emits the inner run's events back onto the OUTER bus — but only the kinds
its ExportMap declares. It presents the ordinary Producer contract
`start(input) -> AsyncIterable[Event]`, so the outer runtime treats it like any Producer:
the translated outer-schema events it yields go through ordinary OUTER admission, and THAT
is the entire backpressure story (§20) — outer congestion slows the embedded Producer's
yields; the inner run proceeds untouched at its own root, throttled only at this export
point. There is no second backpressure path.

OPERATOR NOTE: because the inner run is NOT throttled by outer congestion, under sustained
outer backpressure with a fast inner Producer the INNER RECORD is the buffer and grows ON
DISK at the inner root (bounded by inner termination — the inner run finishes regardless of
how fast the outer side drains). A congested export point therefore manifests as inner-root
disk growth, not as inner stalling; size it for the inner run's full output, not the export
rate.

Rules (§20):
  - The boundary translator subscribes to EXACTLY the export-mapped inner kinds (an
    inner-side read of the inner record via the read-only follower). Per matching inner
    frame it builds the outer-schema event and yields it; the outer append cycle validates
    it at the outer boundary like any emission. PROVENANCE: the inner→outer link is at RUN
    granularity — the inner record root is recorded in the outer TriggerFired.resolved_input
    and an inner-run failure carries the inner run_id on substrate.ProducerFailed. §20 also
    asks for a PER-FRAME {inner_run_id, inner_seq} stamp "into producer metadata", but the
    locked wire ProducerRef is {kind,instance,parent} (no metadata slot) and an outer kind
    may not be substrate.*, so per-frame inner provenance has nowhere to ride on the current
    envelope — surfaced as P-COMPOSITION-INNER-PROVENANCE (proposals.json) for an Architect
    ruling + vocab bump; NOT stamped here.
  - Default export = the inner `substrate.RunFinalised` payload only (carrying the inner
    record root). Inner `substrate.*` control-plane events NEVER cross unless explicitly
    mapped; unmapped application kinds never cross.
  - Inner run failure surfaces as ONE `substrate.ProducerFailed` on the outer bus carrying
    the inner `run_id`; the inner record stays complete at its own root.
  - Nesting depth is unbounded (F-COMP-3) — but each level constructs its own
    Runtime/writer/admission-queue/log/root, so depth costs real RAM + tasks per level.
    Unbounded is a semantic guarantee, not a claim that depth is free.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any

from msgspec import Struct

from .kernel.kinds import RUN_FINALISED, RUN_STARTED, RunStatus
from .kernel.errors import SubstrateError
from .kernel.log.live import LiveRecord
from .kernel.producer import Producer
from .kernel.runtime import Runtime
from .kernel.registration import Budget, Registrable

# An export rule: the outer Struct type to emit for a given inner kind, plus a transform
# that builds it from the inner frame's payload dict. The transform defaults to splatting
# the inner payload into the outer Struct (outer_type(**inner_payload)).
ExportRule = tuple[type, Callable[[dict[str, Any]], Any]]


class EmbeddedRunFailed(SubstrateError):
    """An embedded substrate's inner run did not finalise normally. Raised by the embedded
    Producer so the OUTER runtime records ONE substrate.ProducerFailed carrying the inner
    run_id (technical §20). The inner record stays complete at its own root."""

    def __init__(self, message: str, *, inner_run_id: str, inner_root: str) -> None:
        super().__init__(message)
        self.inner_run_id = inner_run_id
        self.inner_root = inner_root


def _default_transform(outer_type: type) -> Callable[[dict[str, Any]], Any]:
    """The default translator for an export rule: splat the inner frame's payload dict into
    the outer Struct. Authors pass an explicit transform when the shapes differ."""

    def _t(inner_payload: dict[str, Any]) -> Any:
        return outer_type(**inner_payload) if inner_payload else outer_type()

    return _t


def _inner_kind(inner: type) -> str:
    """The event kind an inner Struct names on the inner bus: a lifecycle Struct carries its
    dotted kernel kind as a `wire_kind` ClassVar (`substrate.RunFinalised`); an application Struct's
    kind is its class name. Same rule as `declaration._wire_kind`."""
    return str(getattr(inner, "wire_kind", inner.__name__))


def _to_rule(rule: type | ExportRule) -> ExportRule:
    if isinstance(rule, tuple):
        return rule
    return (rule, _default_transform(rule))


@dataclass(frozen=True)
class EmbeddedSubstrate:
    """The declaration of an embedded substrate (technical §20; design r4 "Same-bus merge and
    embedding"): the inner `topology`, the ExportMap `exports` keyed by the inner event's Struct
    CLASS (value: an outer Struct type, or an `(outer_type, transform)` pair), the
    `default_export` carrier for the inner RunFinalised, and the inner poll interval.

    The export map lives HERE, on the declaration. `export_map` is its wire form
    `{inner_kind_name -> outer_schema_name}` — what the RunStarted manifest records — and
    `producer_kind(embedded=...)` reads it directly, so no factory is built to find it. `start()`
    builds the Producer the declaration describes.

    Inner `substrate.*` kinds NEVER cross unless explicitly mapped; unmapped application kinds
    never cross."""

    topology: Registrable
    exports: Mapping[type, type | ExportRule] = field(default_factory=dict)
    default_export: type | ExportRule | None = None
    inner_poll_ms: int = 5

    @property
    def rules(self) -> dict[str, ExportRule]:
        """The translation rules keyed by inner kind NAME (the string the inner record carries).
        The default export installs a RunFinalised rule unless `exports` already maps it."""
        rules: dict[str, ExportRule] = {
            _inner_kind(k): _to_rule(v) for k, v in self.exports.items()
        }
        if self.default_export is not None and RUN_FINALISED not in rules:
            rules[RUN_FINALISED] = _to_rule(self.default_export)
        return rules

    @property
    def export_map(self) -> dict[str, str]:
        """Wire form of the map: `{inner_kind_name -> outer_schema_name}`, as the manifest
        records it."""
        return {
            inner: getattr(outer_type, "__name__", str(outer_type))
            for inner, (outer_type, _t) in self.rules.items()
        }

    def start(self) -> Callable[[Any], AsyncIterator[Any]]:
        """The Producer this declaration describes."""
        return embedded_substrate(
            self.topology,
            exports=self.exports,
            default_export=self.default_export,
            inner_poll_ms=self.inner_poll_ms,
        )


@dataclass(frozen=True, kw_only=True)
class Embedded[In, Out](Producer[In, Out]):
    """A Producer whose body runs an inner substrate and exports only the mapped inner kinds
    onto the outer bus."""

    substrate: Any  # EmbeddedSubstrate

    @property
    def export_map(self) -> dict[str, str]:
        return dict(self.substrate.export_map)

    def start(self) -> Callable[[Any], AsyncIterator[Any]]:
        start: Callable[[Any], AsyncIterator[Any]] = self.substrate.start()
        return start

    @classmethod
    def of(
        cls,
        topology: Any,
        emits: tuple[type[Out], ...],
        *,
        exports: Mapping[type, Any] | None = None,
        default_export: Any = None,
        inner_poll_ms: int = 5,
        key: object = None,
        deterministic: bool = False,
        name: StrEnum | None = None,
        namespace: str | None = None,
        budget: Budget | None = None,
        author_version: str | None = None,
        schema_version: int = 1,
    ) -> Embedded[In, Out]:
        sub = EmbeddedSubstrate(topology, exports or {}, default_export, inner_poll_ms)
        return cls(
            body=sub.start(),
            emits=emits,
            key=key,
            deterministic=deterministic,
            name=name,
            namespace=namespace,
            budget=budget,
            author_version=author_version,
            schema_version=schema_version,
            substrate=sub,
        )


def embedded_substrate(
    topology: Registrable,
    *,
    exports: Mapping[type, type | ExportRule] | None = None,
    default_export: type | ExportRule | None = None,
    inner_poll_ms: int = 5,
) -> Callable[[Any], AsyncIterator[Any]]:
    """Build a Producer (the `start` callable) that runs `topology` as an INNER substrate and
    exports the mapped inner kinds onto the outer bus (technical §20).

    `exports` maps an inner event Struct CLASS to either an outer Struct TYPE (default transform =
    splat the inner payload) or an `(outer_type, transform)` pair. The map is not carried by the
    returned callable: register the Producer through an `EmbeddedSubstrate` declaration so the
    manifest reads the map from the declaration. Inner `substrate.*` kinds
    NEVER cross unless explicitly mapped; unmapped application kinds never cross.

    DEFAULT EXPORT (F-COMP-1 / §20: "default export = inner RunFinalised only"): the inner
    `substrate.RunFinalised` is exported by default. Because an OUTER Producer kind may not
    emit a `substrate.*` kind (reserved namespace, F-OBS-5), the default export needs an
    author-named OUTER carrier Struct — pass it as `default_export` (a type, or an
    (outer_type, transform) pair; the transform receives the inner RunFinalised payload,
    which carries the inner root / finalisation_payload). When `default_export` is given and
    `exports` does not already map RunFinalised, a RunFinalised→default_export rule is
    installed. If NEITHER is given, the inner RunFinalised does not cross as a frame — the
    inner root is still recorded in the outer TriggerFired resolved input (the §20 provenance
    link) and the inner record is complete at its own root. (The "default export = RunFinalised"
    wording assumes an outer carrier; that the carrier must be author-named is a tech-spec §20
    flow-back — see BLACKBOARD.)

    The returned callable is the Producer `start`: the outer runtime calls it with the
    resolved input (which carries the inner record root as `EmbeddedInput.inner_root`) and
    consumes the translated outer events under outer admission.

    CONTRACT — every embedded-substrate topology MUST thread `inner_root` in the embedded
    Producer's resolved input (e.g. `Initial(embedded, EmbeddedInput(inner_root=str(path)))`,
    or a trigger input_builder that supplies it). This is a deliberately STRICTER contract
    than an optional fallback: it is the correct trade for run-granularity provenance — the
    inner root is then unconditionally recorded in the outer TriggerFired.resolved_input, so
    the inner run is always citable from the outer record (§20). Omitting it raises
    InnerRootRequired, which surfaces as a recorded outer substrate.ProducerFailed (not a
    fabricated, un-citable fallback root)."""

    rules = EmbeddedSubstrate(topology, exports or {}, default_export, inner_poll_ms).rules

    async def start(input: Any) -> AsyncIterator[Any]:
        # The inner record root comes from the input (the outer TriggerFired's resolved input
        # records it, §20); an input without one is refused. Each embedding gets its OWN root —
        # the inner record is complete and independent there.
        inner_root = _inner_root_from_input(input)
        inner_rt = Runtime(inner_root)
        run_task: asyncio.Task[Any] = asyncio.ensure_future(inner_rt.run(topology))
        follower = LiveRecord(inner_root, poll_ms=inner_poll_ms)
        inner_run_id = ""

        async def _drain_translate() -> AsyncIterator[Any]:
            nonlocal inner_run_id
            for env in follower.read_new():
                kind = str(env.get("kind", ""))
                if kind == RUN_STARTED:
                    rid = (env.get("payload") or {}).get("run_id")
                    if isinstance(rid, str):
                        inner_run_id = rid
                rule = rules.get(kind)
                if rule is None:
                    continue  # unmapped (incl. every inner substrate.* unless mapped): no cross
                payload = env.get("payload") or {}
                # A FAILURE RunFinalised (reason: view_failure / kernel_error) must NOT be
                # translated through a success carrier: its payload is {reason,view,seq,error},
                # which would mis-splat into the success Struct -> an outer
                # ProducerEmittedInvalidEvent IN ADDITION to the ProducerFailed (double signal).
                # The default/RunFinalised export carries the SUCCESS finalisation only;
                # inner-run failure surfaces solely as the one outer ProducerFailed below.
                if kind == RUN_FINALISED and isinstance(payload, dict) and payload.get("reason"):
                    continue
                _outer_type, transform = rule
                # build the outer Struct; the outer append cycle validates it at the boundary
                yield transform(payload if isinstance(payload, dict) else {})

        result = None
        try:
            # Translate inner frames as they appear; each yield is subject to OUTER admission
            # (the runtime's _submit_emission), which is the whole backpressure story.
            # NOTE (final-drain ordering, load-bearing): run_task.done() flips only AFTER the
            # inner Runtime.run() coroutine returns, which is AFTER its finally closes+flushes
            # the inner record (runtime.py). So when the loop exits, the inner record's bytes
            # — incl. RunFinalised — are already on disk, and the final drain reads them. A
            # missed inner fsync-before-return would silently drop the last exported frames.
            while not run_task.done():
                async for outer_event in _drain_translate():
                    yield outer_event
                await asyncio.sleep(inner_poll_ms / 1000.0)
            # final drain: inner frames written between the last poll and inner completion
            async for outer_event in _drain_translate():
                yield outer_event
            result = run_task.result()  # re-raises if the inner run task itself raised
        finally:
            if not run_task.done():
                run_task.cancel()
                try:
                    await run_task
                except (asyncio.CancelledError, Exception) as exc:  # noqa: BLE001 — kernel cleanup path (REVIEW-2026-08-28 Q7): cannot propagate from finally; log the class name so a bug during teardown leaves a trace on stderr rather than silent information loss.
                    import logging

                    logging.getLogger(__name__).warning(
                        "composition cleanup swallowed inner run cancel: %r", exc
                    )

        # Inner failure surfaces as ONE outer ProducerFailed carrying the inner run_id (§20).
        # The run_id is taken from the inner RunResult (authoritative + always present), NOT
        # scraped from polled frames (which could be empty under a fast inner-failure race).
        if result is not None and getattr(result, "status", None) == RunStatus.FAILED:
            rid = getattr(result, "run_id", "") or inner_run_id
            raise EmbeddedRunFailed(
                f"embedded substrate inner run {rid} failed",
                inner_run_id=rid,
                inner_root=str(inner_root),
            )

    return start


class InnerRootRequired(ValueError):
    """An embedded substrate's resolved input did not carry `inner_root`. §20 requires the
    inner record root to be RECORDED in the outer TriggerFired's resolved input so the inner
    run is citable from the outer record (run-granularity provenance). A fallback root chosen
    here would be recorded NOWHERE on the outer bus and the inner run would be un-citable, so
    we refuse rather than create an un-traceable inner run. Raised inside the embedded
    Producer; surfaces as a recorded outer event (ProducerFailed/InputBuildFailed)."""


class EmbeddedInput(Struct, frozen=True):
    """The typed input an embedded substrate's Producer is fired with: the inner record root.
    msgspec encodes it to the `{"inner_root": "<path>"}` object the recorded
    TriggerFired.resolved_input carries (§20 run-granularity provenance), so the record bytes
    are those of the bare dict it replaces. Embedding topologies build this; a mapping with the
    same key (a replayed or parked record, the `b.initial(..., input={...})` builder) is still
    read by `_inner_root_from_input`."""

    inner_root: str


_INNER_ROOT_MESSAGE = (
    "embedded substrate input must carry 'inner_root' (the inner record root, recorded in "
    "the outer TriggerFired.resolved_input for run-granularity provenance — §20)"
)


def _inner_root_from_input(input: Any) -> Path:
    """The inner record root, read REQUIRED from the resolved input (the outer TriggerFired
    records it, §20 — that recording IS the run-granularity provenance link). Refuse if
    absent: a fabricated fallback root would be citable from nowhere on the outer record.
    The input is an `EmbeddedInput`, or a mapping carrying `inner_root`."""
    if isinstance(input, EmbeddedInput):
        if input.inner_root:
            return Path(input.inner_root)
        raise InnerRootRequired(_INNER_ROOT_MESSAGE)
    get = getattr(input, "get", None)
    if callable(get):
        root = get("inner_root")
        if root:
            return Path(root)
    raise InnerRootRequired(_INNER_ROOT_MESSAGE)
