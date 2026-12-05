# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The public API surface (F-API-1). Everything else is private; the CLI is required
to import only from here (F-API-6, enforced by import-linter in CI).

Public exception catch-surface (design §6.3): the exceptions an api-only consumer can
reasonably need to catch BY TYPE are re-exported here — the run/config errors
(SubstrateError + BusLockedError/RegistrationError/UnsupportedPlatformError/FsyncError),
the inspection errors (ProducerNotFound/SequenceOutOfRange), the input-sealing error
(InputTypeError), and the replay errors (ReplayError/RecordIncompleteError). DELIBERATELY
NOT re-exported (an explicit decision, not an oversight): the record-INTERNAL integrity
exceptions TornFrameError / CRCMismatchError / FrameTooLargeError, the cycle-internal
ReentrantAppendError, and the encoding-internal NonCanonicalValueError. These are not a
public catch surface — torn/crc faults are handled by recovery and surfaced as recovery
reports or RecordIncompleteError; a non-canonical emission becomes a recorded
ProducerEmittedInvalidEvent (never raised to the caller); FrameTooLargeError cannot reach a
caller (oversized payloads are blob-offloaded before framing: emissions, injected events and the
invalid-emission wrapper since 2026-10-08, lens audit F019/F040; a failed append consumes no seq); ReentrantAppendError is a
programming bug, not a condition to catch. All are reachable via the SubstrateError base if
truly needed."""

from __future__ import annotations

import os as _os
from pathlib import Path
from typing import Any

from .kernel.constants import (
    FAILURE_KINDS,
    INITIAL_TRIGGER_ID,
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    LIFECYCLE_KINDS,
    PREDICATE_QUARANTINED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    RunFailureReason,
    RunStatus,
)
from .kernel.encoding import canonical_bytes, content_hash
from .kernel.errors import (
    BusLockedError,
    FsyncError,
    InputTypeError,
    ProducerNotFound,
    RecordGapError,
    UnsupportedFrameVersion,
    RecordIncompleteError,
    SequenceOutOfRange,
    SubstrateError,
    UnsupportedPlatformError,
    describe_error,
)
from .composition import EmbeddedRunFailed, EmbeddedSubstrate, embedded_substrate
from .kernel.termination import Decision, TerminationPolicy
from .termination import (
    all_completed,
    all_of,
    any_of,
    cancel_all_others,
    finalise_on,
    pause_await_input,
    quiescence,
    threshold_count,
)
from .kernel.runtime import (
    RecordNotAtRestError,
    RunResult,
    Runtime,
    append_at_rest,
    current_record_root,
)
from .kernel.topology import (
    Budget,
    Cap,
    RegistrationError,
    get_topology,
    register_topology,
)
from .kernel.trigger import Logical, Once, PerEvent, PerKey, WallClock, WhileTrue
from .views import BufferView, KindBuffer, KindCount, PerKindLatest, StartedCompletedCounts
from .projections.graph import (
    ProducerInstance,
    ProducerNode,
    ProducerStatus,
    RouteEdge,
    RunGraph,
    TopologyGraph,
    TriggerEdge,
    run_graph,
    topology_graph,
)
from .projections.inspect import (
    Divergence,
    FrameDiff,
    all_divergences,
    decisions_between,
    explain_producer,
    first_divergence,
    load_name_map,
    trace_ancestry,
    view_at,
)
from .projections.narrate import NarrationLine, NarrationSummary, narrate, narration_summary
from .projections.replay import HashMismatch, ReplayError, ReplayResult, assert_replayable, replay
from .kernel.protocols import Producer, ProducerFactory, Responder, TriggerContext, View
from .kernel.log.live import LiveRecord, attach
from .kernel.log.read_model import Explanation
from .kernel.log.record import (
    Always,
    Interval,
    NoFsync,
    has_torn_tail,
    read_first_envelope,
    read_last_envelope,
    read_range,
    read_record,
    recover_open_segment,
    resolve_blob_payload,
)
from .kernel.log.sidecar import read_sidecar
from .testing import assert_event, assert_no_event, assert_sequence
from .kernel.event import BlobRef, Event, ProducerRef, Subscription

__all__ = [
    # lifecycle kind constants (the locked vocabulary)
    "LIFECYCLE_KINDS",
    "FAILURE_KINDS",
    "INITIAL_TRIGGER_ID",
    "RUN_STARTED",
    "TRIGGER_FIRED",
    "INPUT_BUILD_FAILED",
    "PRODUCER_STARTED",
    "PRODUCER_EMITTED_INVALID",
    "PRODUCER_COMPLETED",
    "PRODUCER_FAILED",
    "PRODUCER_CANCELLED",
    "INJECTION_APPLIED",
    "PREDICATE_QUARANTINED",
    "TERMINATION_MATCHED",
    "RUN_FINALISED",
    # data
    "Event",
    "BlobRef",
    "ProducerRef",
    "Subscription",
    # primitives / protocols
    "Producer",
    "ProducerFactory",
    "Responder",
    "View",
    "TriggerContext",
    "BufferView",
    "KindBuffer",
    "KindCount",
    "PerKindLatest",
    "StartedCompletedCounts",
    "Once",
    "PerEvent",
    "PerKey",
    "WhileTrue",
    "Logical",
    "WallClock",
    "TerminationPolicy",
    "Decision",
    "threshold_count",
    "finalise_on",
    "all_completed",
    "quiescence",
    "pause_await_input",
    "cancel_all_others",
    "any_of",
    "all_of",
    # topology + execution
    "register_topology",
    "get_topology",
    "Budget",
    "Cap",
    "Runtime",
    "RunResult",
    # records
    "read_range",
    "read_record",
    "has_torn_tail",
    "read_first_envelope",
    "read_last_envelope",
    "resolve_blob_payload",
    "current_record_root",
    "append_at_rest",
    "RecordNotAtRestError",
    "recover_open_segment",
    "Interval",
    "Always",
    "NoFsync",
    "canonical_bytes",
    "content_hash",
    # live attach (technical §13, F-PERS-4)
    "attach",
    "LiveRecord",
    # off-bus sidecars (technical §3.8, §6.4)
    "read_sidecar",
    # composition — substrate as a Producer (technical §20, F-COMP)
    "embedded_substrate",
    "EmbeddedSubstrate",
    "EmbeddedRunFailed",
    # the public exception hierarchy (design §6.3) — so an api-only consumer (the CLI is
    # the standing proof) handles errors BY TYPE, not by string-matching class names.
    "SubstrateError",
    # an exception as the text a record or a message carries (K297; design §6.2)
    "describe_error",
    "BusLockedError",
    "RegistrationError",
    "UnsupportedPlatformError",
    "FsyncError",
    "ProducerNotFound",
    "SequenceOutOfRange",
    "InputTypeError",
    "ReplayError",
    "RecordIncompleteError",
    "RecordGapError",
    "UnsupportedFrameVersion",
    # replay (technical §12)
    "replay",
    "assert_replayable",
    "ReplayResult",
    "HashMismatch",
    # inspection / provenance / divergence (technical §14)
    "explain_producer",
    "trace_ancestry",
    "view_at",
    "decisions_between",
    "first_divergence",
    "all_divergences",
    "load_name_map",
    "Explanation",
    "Divergence",
    "FrameDiff",
    # narration — the legible prose projection (Wave 14)
    "narrate",
    "narration_summary",
    "NarrationLine",
    "NarrationSummary",
    # graph projections — the structure + run-as-graph the UI renders (Wave 12 prep)
    "topology_graph",
    "run_graph",
    "TopologyGraph",
    "ProducerNode",
    "TriggerEdge",
    "RouteEdge",
    "RunGraph",
    "ProducerStatus",
    "RunStatus",
    "RunFailureReason",
    "ProducerInstance",
    # test helpers
    "assert_event",
    "assert_no_event",
    "assert_sequence",
    # configuration — the per-user state root (config-externalization, sprint 246)
    "substrate_home",
    # bundle loading surface — restored on 2026-12-04 after sprint 519 moved bundles into
    # session; a lazy `__getattr__` below imports each name from
    # `substrate.session.bundles` at attribute-access time, so the import does
    # not run at module-load and the wave-C-2 session→runs→tool_loop cycle stays broken.
    "BundleError",  # noqa: F822 — resolved lazily by __getattr__ below
    "BundleNotFoundError",  # noqa: F822 — resolved lazily by __getattr__ below
    "list_bundles",  # noqa: F822 — resolved lazily by __getattr__ below
    "load_bundle",  # noqa: F822 — resolved lazily by __getattr__ below
]


# Lazy re-exports to keep `substrate.api.BundleError` etc. working without creating an
# import-time cycle. Sprint 519 moved `bundles.py` into `topologies/session/`, so a direct
# `from .session.bundles import …` at module scope forms
# api → session → tool_loop → api. Attribute-time resolution sidesteps that, because by
# the time a caller reads `substrate.api.load_bundle`, every module has finished loading.
_LAZY_BUNDLE_NAMES = frozenset(
    {"BundleError", "BundleNotFoundError", "list_bundles", "load_bundle"}
)


def __getattr__(name: str) -> Any:
    if name in _LAZY_BUNDLE_NAMES:
        from .session import bundles as _bundles

        return getattr(_bundles, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


# r4:579 inlined `substrate_home` here after sprint 519 moved `bundles` out of api's import
# cycle; the old `substrate.home` module is gone, and api is the single public home for it.
def substrate_home() -> Path:
    """The root of substrate's per-user state tree.

    Returns ``Path(os.environ["SUBSTRATE_HOME"])`` when set, else ``Path.home() / ".substrate"``.
    """
    raw = _os.environ.get("SUBSTRATE_HOME")
    if raw:
        return Path(raw)
    return Path.home() / ".substrate"
