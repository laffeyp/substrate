# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Producer that runs an inner Runtime at its own record root and yields the exported events."""

# NOTE: This seems like an idea that's also over complicated. The comment above has a lot of detail
# for something that's like very simple... That tells me that this inner and outer distinction is
# probably not necessary. It probably just follows from the core substrate ideas... or could be made
# much simpler.
from __future__ import annotations

import asyncio
import logging
from collections.abc import AsyncIterator, Callable, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING, Any

from msgspec import Struct

from ..event.kinds import RUN_FINALISED, RUN_STARTED, recorded_kind
from ..record.live import LiveRecord
from ..runtime.execution import Runtime
from ..runtime.run_result import RunStatus
from .exceptions import (
    EmbeddedRunFailed as EmbeddedRunFailed,
    EmbeddedRunFailedError,
    InnerRootRequired as InnerRootRequired,
    InnerRootRequiredError,
)
from .producer import Body, Budget, Producer

if TYPE_CHECKING:
    from ..topology.topology import Topology

ExportRule = tuple[type, Callable[[dict[str, Any]], Any]]


def _default_transform[Out](outer_type: type[Out]) -> Callable[[dict[str, Any]], Out]:

    def build_outer_event(inner_payload: dict[str, Any]) -> Out:
        return outer_type(**inner_payload)

    return build_outer_event


def _to_rule(rule: type | ExportRule) -> ExportRule:
    if isinstance(rule, tuple):
        return rule
    return (rule, _default_transform(rule))


@dataclass(frozen=True)
class EmbeddedSubstrate:
    topology: Topology
    exports: Mapping[type, type | ExportRule] = field(default_factory=dict)
    default_export: type | ExportRule | None = None
    inner_poll_ms: int = 5

    @property
    def rules(self) -> dict[str, ExportRule]:
        rules: dict[str, ExportRule] = {
            recorded_kind(inner): _to_rule(rule) for inner, rule in self.exports.items()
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

    def body_for_run(self) -> Body[In, Out]:
        return self.start()

    @classmethod
    def of(
        cls,
        topology: Topology,
        emits: tuple[type[Out], ...],
        *,
        exports: Mapping[type, type | ExportRule] | None = None,
        default_export: type | ExportRule | None = None,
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
    topology: Topology,
    *,
    exports: Mapping[type, type | ExportRule] | None = None,
    default_export: type | ExportRule | None = None,
    inner_poll_ms: int = 5,
) -> Callable[[Any], AsyncIterator[Any]]:

    rules = EmbeddedSubstrate(topology, exports or {}, default_export, inner_poll_ms).rules

    async def start(input: object) -> AsyncIterator[Any]:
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
                    logging.getLogger(__name__).warning(
                        "composition cleanup swallowed inner run cancel: %r", exc
                    )

        if result is not None and getattr(result, "status", None) == RunStatus.FAILED:
            rid = getattr(result, "run_id", "") or inner_run_id
            raise EmbeddedRunFailedError(
                f"embedded substrate inner run {rid} failed",
                inner_run_id=rid,
                inner_root=str(inner_root),
            )

    return start


class EmbeddedInput(Struct, frozen=True):
    inner_root: str


_INNER_ROOT_MESSAGE = (
    "embedded substrate input must carry 'inner_root' (the inner record root, recorded in "
    "the outer TriggerFired.resolved_input for run-granularity provenance — §20)"
)


def _inner_root_from_input(input: object) -> Path:
    if isinstance(input, EmbeddedInput):
        if input.inner_root:
            return Path(input.inner_root)
        raise InnerRootRequiredError(_INNER_ROOT_MESSAGE)
    get = getattr(input, "get", None)
    if callable(get):
        root = get("inner_root")
        if root:
            return Path(root)
    raise InnerRootRequiredError(_INNER_ROOT_MESSAGE)
