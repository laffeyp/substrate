# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What `RunStarted` records about a registration."""

from __future__ import annotations

from typing import Any

import msgspec
from msgspec import UNSET

from .kinds import VOCAB_VERSION
from .lifecycle import (
    Fingerprint,
    ProducerKindManifest,
    RouteManifest,
    RunStarted,
    TopologyManifest,
    TriggerManifest,
)
from .log.record_writer import FsyncPolicy
from .registration import Registration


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
        # Drop `description` from the embedded JSON schemas. It carries the Struct's docstring,
        # which is prose, not part of the structural contract the manifest pins (types / required
        # / schema_version). It is also NON-DETERMINISTIC ACROSS PYTHON VERSIONS: CPython 3.13+
        # dedents docstrings at compile time, so a multi-line Struct docstring serializes to
        # different bytes on 3.13/3.14 vs 3.12 — which stranded three bundled topologies' committed
        # records cross-version (RunStarted divergence, CI red on the py3.13/3.14 matrix cells).
        # Stripping it makes the manifest depend only on structure, byte-identical across versions.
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
                # the author's determinism flag — load-bearing for the Level-3(a) replay
                # precondition (F-RPLY-1; replay._producer_kinds_deterministic).
                deterministic=pk.deterministic,
                fingerprint=Fingerprint(
                    qualname=getattr(pk.factory, "__qualname__", repr(pk.factory)),
                    author_version=pk.author_version,
                ),
                # composition export map (F-COMP-1 / §20): for an EMBEDDED-substrate kind,
                # record the {inner_kind -> outer_schema} map — DERIVED from the embedded
                # substrate's OWN map (the single source of truth), so the recorded boundary
                # can never drift from the map the translator uses. None (omitted from the
                # wire) for a non-embedded kind. Makes the boundary observable in RunStarted
                # (conformance check 7).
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
            # topology-level union of every embedded kind's export map — a convenience
            # aggregate DERIVED from the per-kind producer_kinds[].export_map (the single
            # source); empty when the topology embeds no substrate. (Observability per
            # check 7; the authoritative per-kind maps are on the producer_kinds entries.)
            exports={
                inner: outer
                for pk in reg.producer_kinds.values()
                if pk.export_map
                for inner, outer in pk.export_map.items()
            },
            # the initial Producer kinds, from the same registration the `__initial__`
            # firings in `_bootstrap` come from (vocabulary v0.7).
            initial_producers=[init.kind for init in reg.initials],
        ),
        baseline=reg.baseline,
        config={
            "fsync": type(fsync).__name__,
            "admission": admission,
            "budget_us": budget_us,
            "hysteresis_k": hysteresis_k,
            "replay_ceiling": replay_ceiling,
            # the signal-vocabulary version this record was written against — distinct
            # from a per-kind wire schema; lets replay/inspection self-describe (v0.2
            # added TriggerFired.instance/factory + input_blob).
            "vocab_version": VOCAB_VERSION,
        },
    )
    return msgspec.to_builtins(manifest)  # type: ignore[no-any-return]
