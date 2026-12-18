# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The reserved lifecycle vocabulary.

The reserved-namespace rule and the twelve lifecycle kinds are from
kernel v15 / product F-LIFE-1 / the locked vocabulary process/signals/current.json
(the version chain is additive; each file sits beside the last, no deletions).

Two versions move independently here. The EMITTED-SIGNAL vocabulary — the twelve
`substrate.*` lifecycle kinds and their payloads, which `RunStarted.config.vocab_version`
stamps onto every record — is at 0.8 (`VOCAB_VERSION` below). The DECLARATION vocabulary —
Topology, Trigger, Body, Fragment, Initial, Join as design entities, plus the session View
names — is at 0.8 (`current.json` -> `0.8.json`). v0.5 to v0.7 changed no lifecycle kind
(their rationale docs) and left the emitted stamp at 0.4. v0.8 adds `RunStarted.previous_run_id`
and states the run boundary per run; building blocks B9 emits it and sets the stamp to 0.8.
`tests/kernel/test_vocabulary_parity.py` gates the twelve kinds against `kernel/lifecycle.py`.
"""

from __future__ import annotations

import enum as _enum
from enum import StrEnum

from ..encoding import InvalidReason
from ..event.kinds import (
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
)

__all__ = [
    "FAILURE_KINDS",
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
    "InvalidReason",
    "RunFailureReason",
    "RunPhase",
    "RunStatus",
    "is_reserved",
]


class RunStatus(StrEnum):
    INCOMPLETE = "incomplete"
    PAUSED = "paused"
    FINALISED = "finalised"
    FAILED = "failed"


class RunFailureReason(StrEnum):
    VIEW_FAILURE = "view_failure"
    KERNEL_ERROR = "kernel_error"
    STUCK_QUIESCENT = "stuck_quiescent"


FAILURE_KINDS: frozenset[str] = frozenset(
    {PRODUCER_FAILED, INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, PRODUCER_EMITTED_INVALID}
)


class RunPhase(_enum.StrEnum):
    RUNNING = "running"
    PAUSED = RunStatus.PAUSED.value
    FINALISED = RunStatus.FINALISED.value
    FAILED = RunStatus.FAILED.value

    @property
    def is_terminal(self) -> bool:
        return self in (RunPhase.FINALISED, RunPhase.FAILED)
