# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Substrate — a concurrent streaming dataflow runtime.

You bring computations (Producers) that take typed input and emit a stream of
typed Events; the runtime runs them concurrently, coordinates them through a
single totally-ordered append-only Bus, and creates new Producers dynamically
when Predicates over Views of the log are satisfied (Triggers). All state lives
on the log; the persisted run record is the canonical account of what happened.

The public API is the names in `__all__`, each described in `docs/api.md`. The
kernel spec (v15), product spec (DRAFT 7), technical spec (DRAFT 5) and the
locked vocabulary at process/signals/current.json govern the code behind them.
"""

from .producer.embedded import (
    Embedded,
    EmbeddedInput,
    EmbeddedRunFailed,
    InnerRootRequired,
    embedded_substrate,
)
from .producer.failure import on_failure
from .installation.home import substrate_home
from .topology.join import Join
from .bus import Bus
from ._support.limits import BLOB_THRESHOLD_BYTES
from .trigger.context import Ctx
from .event import BlobRef, Event, Subscription
from ._support.errors import (
    BusLockedError,
    CRCMismatchError,
    FrameTooLargeError,
    FsyncError,
    InputTypeError,
    ProducerNotFound,
    RecordGapError,
    RecordIncompleteError,
    ReentrantAppendError,
    SegmentDamagedError,
    SequenceOutOfRange,
    SubstrateError,
    TornFrameError,
    UnsupportedFrameVersion,
    UnsupportedPlatformError,
    describe_error,
)
from .runtime.external_event import ExternalEvent, RecordNotAtRestError, append_at_rest
from ._support.kinds import (
    LIFECYCLE_KINDS,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    RunStatus,
)
from .runtime.lifecycle_events import (
    ProducerCancelled,
    ProducerCompleted,
    ProducerFailed,
    RunStarted,
)
from .record.blobstore import BlobStore
from .record.live import LiveRecord, attach
from .record.read_model import Record
from .record.record_reader import (
    has_torn_tail,
    read_first_envelope,
    read_last_envelope,
    read_range,
    read_record,
    resolve_blob_payload,
)
from ._support.names import ViewName
from .producer.definition import Producer
from .topology.registration import Budget, Cap, Registration, RegistrationError
from .route import Route, Slot
from .runtime.run_result import RunResult, current_record_root
from .runtime.execution import Runtime
from .termination.policy import Decision, TerminationPolicy, quiescence
from .topology.builder import TopologyBuilder
from .topology.definition import Fragment, Initial, Topology
from .trigger import Once, PerEvent, PerKey, Trigger, WhileTrue
from .view.definition import View
from .predicate.definition import Predicate, completed
from .record.projections.divergence import all_divergences, first_divergence
from .record.read_model import Explanation
from .record.projections.graph import RunGraph, TopologyGraph, run_graph, topology_graph
from .record.projections.narration import (
    NarrationLine,
    NarrationSummary,
    narrate,
    narration_summary,
)
from .record.projections.provenance import (
    decisions_between,
    explain_producer,
    trace_ancestry,
    view_at,
)
from .record.projections.summary import run_name, terminal_output
from .record.replay import ReplayError, ReplayResult, assert_replayable, replay
from .termination.recipes import (
    all_completed,
    all_of,
    any_of,
    cancel_all_others,
    finalise_on,
    pause_await_input,
    threshold_count,
)
from .view.standard import (
    BufferView,
    KindBuffer,
    KindCount,
    PerKindLatest,
    StartedCompletedCounts,
    kind_buffer,
)

from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _dist_version

try:
    __version__ = _dist_version("substrate-kernel")
except PackageNotFoundError:  # pragma: no cover — not installed (bare source tree)
    __version__ = "0.0.0"

del _dist_version, PackageNotFoundError

__all__ = [
    "Topology",
    "TopologyBuilder",
    "Registration",
    "Producer",
    "Event",
    "Bus",
    "View",
    "Predicate",
    "Trigger",
    "Route",
    "TerminationPolicy",
    "Initial",
    "Slot",
    "Ctx",
    "Budget",
    "Cap",
    "Once",
    "PerEvent",
    "PerKey",
    "WhileTrue",
    "ExternalEvent",
    "Runtime",
    "RunResult",
    "RunStatus",
    "Decision",
    "BufferView",
    "KindBuffer",
    "KindCount",
    "PerKindLatest",
    "StartedCompletedCounts",
    "kind_buffer",
    "Join",
    "completed",
    "all_completed",
    "all_of",
    "any_of",
    "cancel_all_others",
    "finalise_on",
    "pause_await_input",
    "quiescence",
    "threshold_count",
    "Embedded",
    "EmbeddedInput",
    "embedded_substrate",
    "on_failure",
    "substrate_home",
    "replay",
    "assert_replayable",
    "Record",
    "read_record",
    "run_name",
    "terminal_output",
    "attach",
    "LiveRecord",
    "ReplayResult",
    "NarrationLine",
    "NarrationSummary",
    "TopologyGraph",
    "RunGraph",
    "Explanation",
    "narrate",
    "narration_summary",
    "topology_graph",
    "run_graph",
    "explain_producer",
    "trace_ancestry",
    "view_at",
    "decisions_between",
    "first_divergence",
    "all_divergences",
    "RUN_FINALISED",
    "RUN_STARTED",
    "LIFECYCLE_KINDS",
    "PRODUCER_STARTED",
    "PRODUCER_COMPLETED",
    "PRODUCER_FAILED",
    "PRODUCER_CANCELLED",
    "TRIGGER_FIRED",
    "TERMINATION_MATCHED",
    "BLOB_THRESHOLD_BYTES",
    "BlobRef",
    "BlobStore",
    "Subscription",
    "ViewName",
    "Fragment",
    "describe_error",
    "append_at_rest",
    "current_record_root",
    "has_torn_tail",
    "read_first_envelope",
    "read_last_envelope",
    "read_range",
    "resolve_blob_payload",
    "RunStarted",
    "ProducerCompleted",
    "ProducerFailed",
    "ProducerCancelled",
    "SubstrateError",
    "BusLockedError",
    "CRCMismatchError",
    "EmbeddedRunFailed",
    "FrameTooLargeError",
    "FsyncError",
    "InnerRootRequired",
    "InputTypeError",
    "ProducerNotFound",
    "RecordGapError",
    "RecordIncompleteError",
    "RecordNotAtRestError",
    "ReentrantAppendError",
    "RegistrationError",
    "ReplayError",
    "SegmentDamagedError",
    "SequenceOutOfRange",
    "TornFrameError",
    "UnsupportedFrameVersion",
    "UnsupportedPlatformError",
]
