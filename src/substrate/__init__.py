# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Substrate runs Producers concurrently on one ordered, append-only Bus and records the run."""

from .producer.embedded import Embedded, EmbeddedInput, embedded_substrate
from .producer.exceptions import (
    EmbeddedRunFailed,
    EmbeddedRunFailedError,
    InnerRootRequired,
    InnerRootRequiredError,
)
from .producer.failure import on_failure
from .producer.input_producer import input_producer
from .producer.topology_producer import Export, topology_producer
from .installation.home import substrate_home
from .topology.join import Join
from .bus import Bus
from .bus.exceptions import ReentrantAppendError
from .record.record_writer import BLOB_THRESHOLD_BYTES
from .trigger.context import Ctx
from .event import BlobRef, Event, Subscription
from .exceptions import (
    BusLockedError,
    CRCMismatchError,
    FsyncError,
    InputTypeError,
    ProducerNotFound,
    ProducerNotFoundError,
    RecordGapError,
    RegistrationError,
    SequenceOutOfRange,
    SequenceOutOfRangeError,
    SubstrateError,
    UnsupportedPlatformError,
)
from .record.exceptions import (
    FrameTooLargeError,
    RecordIncompleteError,
    ReplayError,
    SegmentDamagedError,
    TornFrameError,
    UnsupportedFrameVersion,
    UnsupportedFrameVersionError,
)
from .utils import describe_error
from .runtime.exceptions import RecordNotAtRestError
from .runtime.external_event import ExternalEvent, append_at_rest
from .event.kinds import (
    LIFECYCLE_KINDS,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
)
from .event.lifecycle import (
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
from .producer.producer import Budget, Cap, Producer
from .topology.registration import Registration
from .route import Route, Slot
from .bus.phase import RunStatus
from .termination.policy import Decision, TerminationPolicy, quiescence
from .topology.builder import TopologyBuilder
from .topology.run_result import RunResult, current_record_root
from .topology.runtime import Runtime
from .topology.topology import Fragment, Initial, Topology
from .trigger import Once, PerEvent, PerKey, Trigger, WhileTrue
from .view.view import View, ViewName
from .predicate.predicate import Predicate, completed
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
from .record.replay import ReplayResult, assert_replayable, replay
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
    InstanceCounts,
    KindBuffer,
    KindCount,
    PerKindLatest,
    StartedCompletedCounts,
    kind_buffer,
    kind_count,
    kind_latest,
    producer_buffer,
    started_completed_counts,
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
    "InstanceCounts",
    "KindBuffer",
    "KindCount",
    "PerKindLatest",
    "StartedCompletedCounts",
    "kind_buffer",
    "kind_count",
    "kind_latest",
    "producer_buffer",
    "started_completed_counts",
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
    "Export",
    "input_producer",
    "topology_producer",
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
    "EmbeddedRunFailedError",
    "FrameTooLargeError",
    "FsyncError",
    "InnerRootRequired",
    "InnerRootRequiredError",
    "InputTypeError",
    "ProducerNotFound",
    "ProducerNotFoundError",
    "RecordGapError",
    "RecordIncompleteError",
    "RecordNotAtRestError",
    "ReentrantAppendError",
    "RegistrationError",
    "ReplayError",
    "SegmentDamagedError",
    "SequenceOutOfRange",
    "SequenceOutOfRangeError",
    "TornFrameError",
    "UnsupportedFrameVersion",
    "UnsupportedFrameVersionError",
    "UnsupportedPlatformError",
]
