# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`topology_producer`, a Producer that runs a Topology and yields the events it exports."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Callable, Iterator, Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING, Any

import msgspec

from ..bus.phase import RunStatus
from ..event.kinds import recorded_kind
from ..record.live import LiveRecord
from .exceptions import EmbeddedRunFailedError
from .producer import Producer

if TYPE_CHECKING:
    from ..topology.run_result import RunResult
    from ..topology.topology import Topology

_POLL_S = 0.005


@dataclass(frozen=True)
class Export[Inner, Out]:
    inner: type[Inner]
    outer: type[Out]
    translate: Callable[[Inner], Out]


@dataclass(frozen=True, kw_only=True)
class TopologyProducer[In, Out](Producer[In, Out]):
    exports: tuple[Export[Any, Out], ...]

    @property
    def export_map(self) -> dict[str, str]:
        return {recorded_kind(export.inner): export.outer.__name__ for export in self.exports}


def topology_producer[In, Out](
    topology: Topology,
    exports: tuple[Export[Any, Out], ...],
    *,
    record_root: Callable[[In], Path | str],
    key: object = None,
    name: StrEnum | None = None,
    deterministic: bool = False,
) -> TopologyProducer[In, Out]:
    by_kind = {recorded_kind(export.inner): export for export in exports}

    async def inner_run(given: In) -> AsyncIterator[Out]:
        root = Path(record_root(given))
        inner_record = LiveRecord(root, resolve_blobs=True)
        run = asyncio.create_task(topology.run(root))
        try:
            is_over = False
            while not is_over:
                finished, _ = await asyncio.wait({run}, timeout=_POLL_S)
                is_over = bool(finished)
                for exported in _exported(by_kind, inner_record.read_new()):
                    yield exported
        finally:
            run.cancel()
            await asyncio.gather(run, return_exceptions=True)
        _refuse_failed_run(run.result())

    return TopologyProducer(
        body=inner_run,
        emits=tuple(dict.fromkeys(export.outer for export in exports)),
        key=key,
        name=name,
        deterministic=deterministic,
        exports=exports,
    )


def _exported[Out](
    by_kind: Mapping[str, Export[Any, Out]], frames: list[dict[str, Any]]
) -> Iterator[Out]:
    for frame in frames:
        export = by_kind.get(frame["kind"])
        if export is not None:
            yield export.translate(msgspec.convert(frame["payload"], export.inner))


def _refuse_failed_run(result: RunResult) -> None:
    if result.status == RunStatus.FAILED:
        raise EmbeddedRunFailedError(
            f"the inner run {result.run_id} failed",
            inner_run_id=result.run_id,
            inner_root=result.record_root,
        )
