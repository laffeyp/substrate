# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What `RunStarted` records about a registration."""

from __future__ import annotations

from typing import Any

import msgspec
from msgspec import UNSET

from .._support.kinds import VOCAB_VERSION
from .lifecycle_events import (
    Fingerprint,
    ProducerKindManifest,
    RouteManifest,
    RunStarted,
    TopologyManifest,
    TriggerManifest,
)
from ..record.record_writer import FsyncPolicy
from ..topology.registration import Registration


def run_manifest(
    reg: Registration,
    *,
    run_id: str,
    name: str | None,
    termination_name: str,
    fsync: FsyncPolicy,
    admission: int,
    budget_us: int,
    hysteresis_k: int,
    replay_ceiling: str,
    previous_run_id: str | None = None,
) -> dict[str, Any]:
    def _no_desc(value: Any) -> Any:
        if isinstance(value, dict):
            return {k: _no_desc(v) for k, v in value.items() if k != "description"}
        if isinstance(value, list):
            return [_no_desc(x) for x in value]
        return value

    producer_kinds: list[ProducerKindManifest] = []
    for pk in reg.producer_kinds.values():
        schemas = {name: _no_desc(msgspec.json.schema(t)) for name, (t, _v) in pk.schemas.items()}
        version = next(iter(pk.schemas.values()))[1] if pk.schemas else 1
        producer_kinds.append(
            ProducerKindManifest(
                kind=pk.kind,
                schema_version=version,
                schemas=schemas,
                deterministic=pk.deterministic,
                fingerprint=Fingerprint(
                    qualname=getattr(pk.factory, "__qualname__", repr(pk.factory)),
                    author_version=pk.author_version,
                ),
                export_map=dict(pk.export_map) if pk.export_map is not None else None,
            )
        )
    manifest = RunStarted(
        run_id=run_id,
        name=name if name is not None else UNSET,
        previous_run_id=previous_run_id if previous_run_id is not None else UNSET,
        topology=TopologyManifest(
            producer_kinds=producer_kinds,
            triggers=[
                TriggerManifest(
                    id=t.id,
                    subscription=sorted(t.subscription.kinds),
                    firing_policy=type(t.policy).__name__,
                    starts=t.starts,
                )
                for t in reg.triggers
            ],
            routes=[RouteManifest(id=r.id, slot=r.slot) for r in reg.routes],
            views=sorted(reg.views),
            policies=[termination_name],
            exports={
                inner: outer
                for pk in reg.producer_kinds.values()
                if pk.export_map
                for inner, outer in pk.export_map.items()
            },
            initial_producers=[init.kind for init in reg.initials],
        ),
        baseline=reg.baseline,
        config={
            "fsync": type(fsync).__name__,
            "admission": admission,
            "budget_us": budget_us,
            "hysteresis_k": hysteresis_k,
            "replay_ceiling": replay_ceiling,
            "vocab_version": VOCAB_VERSION,
        },
    )
    return msgspec.to_builtins(manifest)  # type: ignore[no-any-return]
