# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The runtime: a run's lifecycle events, payloads, Trigger firing, external events and result."""

from .exceptions import RecordNotAtRestError
from .external_event import ExternalEvent, append_at_rest
from .lifecycle_events import (
    INITIAL_TRIGGER_ID,
    LIFECYCLE_STRUCT_BY_KIND,
    Fingerprint,
    InjectionApplied,
    InputBuildFailed,
    PredicateQuarantined,
    ProducerCancelled,
    ProducerCompleted,
    ProducerEmittedInvalidEvent,
    ProducerFailed,
    ProducerKindManifest,
    ProducerStarted,
    RouteManifest,
    RunFailureReason,
    RunFinalised,
    RunStarted,
    TerminationMatched,
    TopologyManifest,
    TriggerFired,
    TriggerManifest,
)
from .payload_resolution import BLOB_THRESHOLD_BYTES, Emission, Lifecycle, resolve_pending
from .run_result import CURRENT_RUNTIME, RunPhase, RunResult, RunStatus, current_record_root
from .subscription_index import SubscriptionIndex
from .trigger_firing import Firing

__all__ = [
    "BLOB_THRESHOLD_BYTES",
    "CURRENT_RUNTIME",
    "Emission",
    "ExternalEvent",
    "Fingerprint",
    "Firing",
    "INITIAL_TRIGGER_ID",
    "InjectionApplied",
    "InputBuildFailed",
    "LIFECYCLE_STRUCT_BY_KIND",
    "Lifecycle",
    "PredicateQuarantined",
    "ProducerCancelled",
    "ProducerCompleted",
    "ProducerEmittedInvalidEvent",
    "ProducerFailed",
    "ProducerKindManifest",
    "ProducerStarted",
    "RecordNotAtRestError",
    "RouteManifest",
    "RunFailureReason",
    "RunFinalised",
    "RunPhase",
    "RunResult",
    "RunStarted",
    "RunStatus",
    "SubscriptionIndex",
    "TerminationMatched",
    "TopologyManifest",
    "TriggerFired",
    "TriggerManifest",
    "append_at_rest",
    "current_record_root",
    "resolve_pending",
]
