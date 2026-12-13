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
from .kernel.envelope import Event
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
    SequenceOutOfRange,
    SubstrateError,
    TornFrameError,
    UnsupportedFrameVersion,
    UnsupportedPlatformError,
)
from .kernel.external_event import ExternalEvent, RecordNotAtRestError
from .kernel.kinds import RUN_FINALISED, RunStatus
from .kernel.log.live import LiveRecord, attach
from .kernel.log.read_model import Record
from .kernel.log.record_reader import read_record
from .kernel.producer import Producer
from .kernel.registration import Budget, Cap, RegistrationError
from .kernel.route import Route, Slot
from .kernel.run_result import RunResult
from .kernel.runtime import Runtime
from .kernel.termination import Decision, TerminationPolicy, quiescence
from .kernel.topology import Initial, Topology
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
    "SequenceOutOfRange",
    "TornFrameError",
    "UnsupportedFrameVersion",
    "UnsupportedPlatformError",
]
