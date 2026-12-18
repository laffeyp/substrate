# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Event part: the Event, its envelope, the Subscription, and the lifecycle kind strings."""

from .event import BlobRef, Event, ProducerRef, Subscription, build_envelope
from .kinds import (
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    LIFECYCLE_KINDS,
    LIFECYCLE_SCHEMA_VERSION,
    PREDICATE_QUARANTINED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RESERVED_PREFIX,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    VOCAB_VERSION,
    is_reserved,
    lifecycle_schema,
)

__all__ = [
    "BlobRef",
    "Event",
    "ProducerRef",
    "Subscription",
    "build_envelope",
    "INJECTION_APPLIED",
    "INPUT_BUILD_FAILED",
    "LIFECYCLE_KINDS",
    "LIFECYCLE_SCHEMA_VERSION",
    "PREDICATE_QUARANTINED",
    "PRODUCER_CANCELLED",
    "PRODUCER_COMPLETED",
    "PRODUCER_EMITTED_INVALID",
    "PRODUCER_FAILED",
    "PRODUCER_STARTED",
    "RESERVED_PREFIX",
    "RUN_FINALISED",
    "RUN_STARTED",
    "TERMINATION_MATCHED",
    "TRIGGER_FIRED",
    "VOCAB_VERSION",
    "is_reserved",
    "lifecycle_schema",
]
