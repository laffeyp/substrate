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

from .composition import (
    Embedded,
    EmbeddedInput,
    EmbeddedRunFailed,
    InnerRootRequired,
    embedded_substrate,
)
from .failure import on_failure
from .home import substrate_home
from .joins import Join
from .kernel.bus import Bus
from .kernel.constants import BLOB_THRESHOLD_BYTES
from .kernel.envelope import BlobRef, Event, Subscription
from .kernel.errors import (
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
from .kernel.external_event import ExternalEvent, RecordNotAtRestError, append_at_rest
from .kernel.kinds import (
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
from .kernel.lifecycle import ProducerCancelled, ProducerCompleted, ProducerFailed, RunStarted
from .kernel.log.blobstore import BlobStore
from .kernel.log.live import LiveRecord, attach
from .kernel.log.read_model import Record
from .kernel.log.record_reader import (
    has_torn_tail,
    read_first_envelope,
    read_last_envelope,
    read_range,
    read_record,
    resolve_blob_payload,
)
from .kernel.names import ViewName
from .kernel.producer import Producer
from .kernel.registration import Budget, Cap, Registration, RegistrationError
from .kernel.route import Route, Slot
from .kernel.run_result import RunResult, current_record_root
from .kernel.runtime import Runtime
from .kernel.termination import Decision, TerminationPolicy, quiescence
from .kernel.topology import Fragment, Initial, Topology
from .kernel.trigger import Ctx, Once, PerEvent, PerKey, Predicate, Trigger, WhileTrue
from .kernel.view import View
from .predicates import completed
from .record_views.divergence import all_divergences, first_divergence
from .kernel.log.read_model import Explanation
from .record_views.graph import RunGraph, TopologyGraph, run_graph, topology_graph
from .record_views.narration import NarrationLine, NarrationSummary, narrate, narration_summary
from .record_views.provenance import decisions_between, explain_producer, trace_ancestry, view_at
from .record_views.summary import run_name, terminal_output
from .replay import ReplayError, ReplayResult, assert_replayable, replay
from .termination import (
    all_completed,
    all_of,
    any_of,
    cancel_all_others,
    finalise_on,
    pause_await_input,
    threshold_count,
)
from .views import (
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
    "LIFECYCLE_KINDS",
    "RUN_FINALISED",
    "RUN_STARTED",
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
