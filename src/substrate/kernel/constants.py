# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Named constants and the reserved lifecycle vocabulary.

Defaults are the technical spec §19 table; all are configurable at `Runtime(...)`
construction. The reserved-namespace rule and the twelve lifecycle kinds are from
kernel v15 / product F-LIFE-1 / the locked vocabulary process/signals/current.json
(the version chain is additive; each file sits beside the last, no deletions).

Two versions move independently here. The EMITTED-SIGNAL vocabulary — the twelve
`substrate.*` lifecycle kinds and their payloads, which `RunStarted.config.vocab_version`
stamps onto every record — is at 0.4 (`VOCAB_VERSION` below). The DECLARATION vocabulary —
Topology, Trigger, Body, Fragment, Initial, Join as design entities, plus the session View
names — is at 0.7 (`current.json` -> `0.7.json`). v0.5, v0.6 and v0.7 changed no lifecycle
kind or ordering rule (their rationale docs); v0.6 added the `turn_state` session View name,
which regenerated the session records' manifest `views` list, and v0.7 added the manifest's
`initial_producers` field, which regenerated every record; both left the emitted stamp at 0.4.
`tests/test_vocabulary_parity_394.py` gates the twelve kinds against `src/substrate/lifecycle.py`.
"""

from __future__ import annotations

from enum import StrEnum

# ── technical spec §19 (normative defaults; all configurable) ──────────────────
SEGMENT_MAX_BYTES = 64 * 1024 * 1024  # 64 MiB — seal cadence vs file-count noise
FRAME_MAX_BYTES = 1 * 1024 * 1024  # 1 MiB — larger payloads belong in the blob store
BLOB_THRESHOLD_BYTES = 64 * 1024  # 64 KiB — frame size vs blob-store churn
ADMISSION_BOUND = 1024  # events — backpressure latency vs burst absorption
FSYNC_INTERVAL_MS = 100  # loss window vs throughput (default policy)
BUDGET_US = 100  # per-Predicate-call budget (N-PERF-2)
HYSTERESIS_K = 3  # consecutive violations before quarantine (§9)
POLL_INTERVAL_MS = 100  # live-attach follower latency (§13)
SIDECAR_FLUSH_MS = 500  # diagnostic sidecar flush cadence (§9)
WRITER_STATS_INTERVAL_MS = 1000  # writer-observability cadence (§6.4)

# ── canonical-encoding bounds (technical spec §4.2) ────────────────────────────
# JCS numbers are IEEE-754 doubles; integers outside this range lose precision and
# MUST be schema-typed as strings instead.
JSON_SAFE_INT_MAX = 2**53 - 1
JSON_SAFE_INT_MIN = -(2**53 - 1)

# ── the emitted-signal vocabulary version (process/signals/current.json -> 0.6.json) ──
# The version of the EMITTED signal vocabulary: the twelve substrate.* lifecycle kinds and
# their payloads. Distinct from a per-kind wire schema `<kind>@N`, and distinct from the
# DECLARATION vocabulary (now 0.7). The lifecycle kinds last changed at 0.4; 0.5, 0.6 and 0.7
# touched no emitted kind or payload (their rationale docs),
# so the record stamp stays 0.4. Recorded in RunStarted.config.vocab_version so a record
# self-describes the emitted vocabulary it was written against, for replay/inspection; the
# golden master compares this field, so it changes only in a record-regeneration stage.
VOCAB_VERSION = "0.4"


# The synthetic trigger_id (and firing_key) a topology-declared initial Producer fires under.
INITIAL_TRIGGER_ID = "__initial__"


class InvalidReason(StrEnum):
    """Why an emission or a value was refused: the `reason` of substrate.ProducerEmittedInvalidEvent
    and of a failed `try_canonical`. One closed set (bare strings in encoding.py,
    the sequencer and conformance)."""

    UNKNOWN_KIND = "unknown_kind"
    SCHEMA_VIOLATION = "schema_violation"
    NON_CANONICAL_VALUE = "non_canonical_value"


# ── reserved namespace + the twelve lifecycle kinds (kernel v15 lifecycle table) ──
RESERVED_PREFIX = "substrate."

RUN_STARTED = "substrate.RunStarted"
TRIGGER_FIRED = "substrate.TriggerFired"
INPUT_BUILD_FAILED = "substrate.InputBuildFailed"
PRODUCER_STARTED = "substrate.ProducerStarted"
PRODUCER_EMITTED_INVALID = "substrate.ProducerEmittedInvalidEvent"
PRODUCER_COMPLETED = "substrate.ProducerCompleted"
PRODUCER_FAILED = "substrate.ProducerFailed"
PRODUCER_CANCELLED = "substrate.ProducerCancelled"
INJECTION_APPLIED = "substrate.InjectionApplied"
PREDICATE_QUARANTINED = "substrate.PredicateQuarantined"
TERMINATION_MATCHED = "substrate.TerminationMatched"
RUN_FINALISED = "substrate.RunFinalised"

# The version every lifecycle frame is written at (`substrate.<Kind>@1`) and the version the
# `lifecycle.py` Structs decode. The writers (`kernel/bus.py`, `kernel/runtime.py`) and the reader
# (`record/read_model.py`) all take it from here, so a bump moves both together. A frame written
# at a higher version is refused by the reader (`UnsupportedFrameVersion`).
LIFECYCLE_SCHEMA_VERSION = 1

LIFECYCLE_KINDS: tuple[str, ...] = (
    RUN_STARTED,
    TRIGGER_FIRED,
    INPUT_BUILD_FAILED,
    PRODUCER_STARTED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_CANCELLED,
    INJECTION_APPLIED,
    PREDICATE_QUARANTINED,
    TERMINATION_MATCHED,
    RUN_FINALISED,
)


def is_reserved(kind: str) -> bool:
    """True if `kind` is in the reserved kernel namespace (F-OBS-5). Producer-declared
    kinds MUST NOT use this prefix; registration rejects collisions."""
    return kind.startswith(RESERVED_PREFIX)


class RunStatus(StrEnum):
    """A run's outcome, as `run_graph` reads it from the record and as `Runtime.run()` returns it
    (`RunResult.status`, which is never INCOMPLETE). INCOMPLETE is no terminal RunFinalised: the
    record is still being written, or torn. bare strings before, compared in eight
    places in the console and typed as a Literal in the runtime."""

    INCOMPLETE = "incomplete"
    PAUSED = "paused"
    FINALISED = "finalised"
    FAILED = "failed"


class RunFailureReason(StrEnum):
    """The RunFinalised reasons that mean the run itself failed (RunStatus.FAILED), as opposed to
    a clean finalise with Producer failures inside it (three literals written in
    the sequencer and runtime and re-listed in graph.py)."""

    VIEW_FAILURE = "view_failure"
    KERNEL_ERROR = "kernel_error"
    STUCK_QUIESCENT = "stuck_quiescent"


# The lifecycle kinds that report an authoring or runtime failure inside a run. A finalised run
# that recorded any of these finished but did not work; summaries count them (# narrate.py and cli.py each kept a copy).
FAILURE_KINDS: frozenset[str] = frozenset(
    {PRODUCER_FAILED, INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, PRODUCER_EMITTED_INVALID}
)


# ─────────────────────────────────────────────────────────────────────────────
# Shared helpers and identifier NewTypes (merged from declaration.py, r4:906-921).
# ─────────────────────────────────────────────────────────────────────────────

import re as _re  # noqa: E402
from typing import NewType as _NewType  # noqa: E402

# Identifier types the runtime computes from the declaration (design review r3,
# "Names on the record"). They are `str` at run time and distinct to the type checker.
ProducerKind = _NewType("ProducerKind", str)
TriggerId = _NewType("TriggerId", str)
RouteId = _NewType("RouteId", str)
ViewName = _NewType("ViewName", str)
InstanceId = _NewType("InstanceId", str)
ContentHash = _NewType("ContentHash", str)
CanonicalValue = _NewType("CanonicalValue", str)


def _kebab(name: str) -> str:
    """Kebab-case a PascalCase / snake_case identifier."""
    return _re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower().replace("_", "-")


def _wire_kind(t: type) -> str:
    """The event kind a Struct type names on the bus. A lifecycle Struct reserves a dotted
    kernel kind via a ``wire_kind`` ClassVar; an application Struct's kind is its class name."""
    wk = getattr(t, "wire_kind", None)
    return wk if isinstance(wk, str) else t.__name__


def _always(_c):  # type: ignore[no-untyped-def]
    return True


# ─────────────────────────────────────────────────────────────────────────────
# RunPhase — merged from the retired kernel/runstate.py (r2 breakdown A7, r4:471-477).
# `RunPhase` replaces the four ad-hoc booleans (terminated/paused/failed/record_closed)
# with one explicit lifecycle enum. The Runtime decides the phase; the Bus reads it each
# cycle to stop appending once the run is terminal. The enum lives in constants.py so both
# bus and runtime can import it without an import cycle.
# ─────────────────────────────────────────────────────────────────────────────

import enum as _enum  # noqa: E402


class RunPhase(_enum.StrEnum):
    """The run's lifecycle phase. Legal transitions: RUNNING -> {FINALISED, PAUSED, FAILED};
    PAUSED is a non-terminal rest (a resume re-enters RUNNING). Terminal phases (FINALISED,
    FAILED) forbid any further bus append (the RUN-BOUNDARY at-most-once rule). `record_closed`
    is tracked separately (on the Runtime) because it is an I/O fact (the fd state), orthogonal
    to the logical phase."""

    RUNNING = "running"
    PAUSED = RunStatus.PAUSED.value
    FINALISED = RunStatus.FINALISED.value
    FAILED = RunStatus.FAILED.value

    @property
    def is_terminal(self) -> bool:
        """A terminal phase forbids further bus appends (RunFinalised is last-if-present)."""
        return self in (RunPhase.FINALISED, RunPhase.FAILED)


# ─────────────────────────────────────────────────────────────────────────────
# substrate_home — the root of substrate's per-user state tree. Inlined here when
# substrate.api was removed (r4:583-598); the kernel is the lowest home that every
# higher layer can reach without inverting the import graph.
# ─────────────────────────────────────────────────────────────────────────────

import os as _os  # noqa: E402
from pathlib import Path as _Path  # noqa: E402


def substrate_home() -> _Path:
    """The root of substrate's per-user state tree.

    Returns ``Path(os.environ["SUBSTRATE_HOME"])`` when set, else ``Path.home() / ".substrate"``.
    """
    raw = _os.environ.get("SUBSTRATE_HOME")
    if raw:
        return _Path(raw)
    return _Path.home() / ".substrate"
