# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`TopologyManifest`, the one schema of a run's self-description (stage 10, design r4 "Topology
manifest").

`Runtime._manifest` builds one from the registered topology and writes it as the `topology`
descriptor of the seq-0 `substrate.RunStarted` frame; `Record.topology()` decodes the same Struct
back; `projections.graph.topology_graph` projects it. Writer and reader share this definition, so
the wire shape has one home (it was a nested dict built in `runtime.py` and read back with
`.get(key, "?")` fallbacks in `graph.py`).

`initial_producers` is the kinds of the topology's initial Producers (`Topology.initial`, in the
order declared). They were never in the manifest: `topology_graph` inferred them from the
`__initial__` `TriggerFired` frames. Vocabulary v0.7 (`P-MANIFEST-INITIAL-PRODUCERS`) makes the
field part of the record. A record written before v0.7 has no such key: the field decodes to
`UNSET` (absent, which differs from the empty list a run with no initials writes), and
`Record.topology()` fills it from the record's `__initial__` firings, so an older record keeps
the initial markers it always had.

The sequences are `list`, the shape the JSON array has on the wire, so `msgspec.to_builtins` of a
decoded manifest equals the recorded dict.

This module defines no lifecycle kind: the twelve `substrate.*` Structs stay in `lifecycle.py`,
which `RunStarted.topology` points here for.
"""

from __future__ import annotations

from typing import Any

from msgspec import UNSET, Struct, UnsetType


class Fingerprint(Struct, frozen=True):
    """Identity of a Producer kind's factory, as far as the record pins it."""

    qualname: str
    author_version: str | None


class ProducerKindManifest(Struct, frozen=True, omit_defaults=True):
    """A registered Producer kind. `schemas` maps each emittable event name to its JSON Schema
    (descriptions stripped, so the bytes do not move across Python versions). `export_map` is
    present only on an embedded-substrate kind (`{inner_kind: outer_schema}`)."""

    kind: str
    schema_version: int
    schemas: dict[str, Any]
    deterministic: bool
    fingerprint: Fingerprint
    export_map: dict[str, str] | None = None


class TriggerManifest(Struct, frozen=True):
    """A Trigger: `subscription` is the sorted event kinds it listens to, `firing_policy` the
    policy class name, `starts` the Producer kind it starts."""

    id: str
    subscription: list[str]
    firing_policy: str
    starts: str


class RouteManifest(Struct, frozen=True):
    """A Route's id and the slot it stages into."""

    id: str
    slot: str


class TopologyManifest(Struct, frozen=True):
    """The `topology` descriptor of `substrate.RunStarted`.

    `producer_kinds`, `triggers`, `routes` and `views` are the registered declarations;
    `policies` is the TerminationPolicy name; `exports` is the union of every embedded kind's
    export map; `initial_producers` is the initial Producer kinds (`Topology.initial`)."""

    producer_kinds: list[ProducerKindManifest]
    triggers: list[TriggerManifest]
    routes: list[RouteManifest]
    views: list[str]
    policies: list[str]
    exports: dict[str, str]
    initial_producers: list[str] | UnsetType = UNSET

    def initial_kinds(self) -> list[str]:
        """The initial Producer kinds; empty when the manifest never stated them. A `Record` fills
        an absent field from the record's `__initial__` firings before handing the manifest out."""
        return [] if isinstance(self.initial_producers, UnsetType) else self.initial_producers
