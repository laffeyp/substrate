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


"""
NOTE: This seems like an idea that's also over complicated. The comment above has a lot of detail for something that's like very simple... 
That tells me that this inner and outer distinction is probably not necessary. It probably just follows from the core substrate ideas... or could be made much simpler. 
"""
from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any

from msgspec import Struct

from .._support.kinds import RUN_FINALISED, RUN_STARTED, RunStatus
from .._support.errors import SubstrateError
from ..record.live import LiveRecord
from .definition import Producer
from ..runtime.execution import Runtime
from ..topology.registration import Budget, Registrable

ExportRule = tuple[type, Callable[[dict[str, Any]], Any]]


class EmbeddedRunFailed(SubstrateError):
    def __init__(self, message: str, *, inner_run_id: str, inner_root: str) -> None:
        super().__init__(message)
        self.inner_run_id = inner_run_id
        self.inner_root = inner_root


def _default_transform(outer_type: type) -> Callable[[dict[str, Any]], Any]:

    def _t(inner_payload: dict[str, Any]) -> Any:
        return outer_type(**inner_payload) if inner_payload else outer_type()

    return _t


def _inner_kind(inner: type) -> str:
    return str(getattr(inner, "wire_kind", inner.__name__))


def _to_rule(rule: type | ExportRule) -> ExportRule:
    if isinstance(rule, tuple):
        return rule
    return (rule, _default_transform(rule))


@dataclass(frozen=True)
class EmbeddedSubstrate:
    topology: Registrable
    exports: Mapping[type, type | ExportRule] = field(default_factory=dict)
    default_export: type | ExportRule | None = None
    inner_poll_ms: int = 5

    @property
    def rules(self) -> dict[str, ExportRule]:
        rules: dict[str, ExportRule] = {
            _inner_kind(k): _to_rule(v) for k, v in self.exports.items()
        }
        if self.default_export is not None and RUN_FINALISED not in rules:
            rules[RUN_FINALISED] = _to_rule(self.default_export)
        return rules

    @property
    def export_map(self) -> dict[str, str]:
        return {
            inner: getattr(outer_type, "__name__", str(outer_type))
            for inner, (outer_type, _t) in self.rules.items()
        }

    def start(self) -> Callable[[Any], AsyncIterator[Any]]:
        return embedded_substrate(
            self.topology,
            exports=self.exports,
            default_export=self.default_export,
            inner_poll_ms=self.inner_poll_ms,
        )


@dataclass(frozen=True, kw_only=True)
class Embedded[In, Out](Producer[In, Out]):
    substrate: Any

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

    rules = EmbeddedSubstrate(topology, exports or {}, default_export, inner_poll_ms).rules

    async def start(input: Any) -> AsyncIterator[Any]:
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
                    continue
                payload = env.get("payload") or {}
                if kind == RUN_FINALISED and isinstance(payload, dict) and payload.get("reason"):
                    continue
                _outer_type, transform = rule
                yield transform(payload if isinstance(payload, dict) else {})

        result = None
        try:
            while not run_task.done():
                async for outer_event in _drain_translate():
                    yield outer_event
                await asyncio.sleep(inner_poll_ms / 1000.0)
            async for outer_event in _drain_translate():
                yield outer_event
            result = run_task.result()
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

        if result is not None and getattr(result, "status", None) == RunStatus.FAILED:
            rid = getattr(result, "run_id", "") or inner_run_id
            raise EmbeddedRunFailed(
                f"embedded substrate inner run {rid} failed",
                inner_run_id=rid,
                inner_root=str(inner_root),
            )

    return start


class InnerRootRequired(ValueError):
    pass


class EmbeddedInput(Struct, frozen=True):
    inner_root: str


_INNER_ROOT_MESSAGE = (
    "embedded substrate input must carry 'inner_root' (the inner record root, recorded in "
    "the outer TriggerFired.resolved_input for run-granularity provenance — §20)"
)


def _inner_root_from_input(input: Any) -> Path:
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
