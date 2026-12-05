# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Byte-identity characterization for the twelve lifecycle Structs (card 366, stage 3).

Each case builds a payload the way the emit site builds it today (a dict literal from
`kernel/sequencer.py` / `kernel/runtime.py`) AND the same payload as the new
`substrate.lifecycle` Struct, then encodes both through `encoding.canonical_bytes` (the
RFC-8785 pipeline) and asserts the bytes are equal. Twelve kinds, every optional-field
variant the emit sites produce, and the `UNSET`-vs-`None` demonstration on TriggerFired.

The dicts here are transcribed from the emit sites, not copied from any run record.
"""

from __future__ import annotations

import msgspec
import pytest

from substrate.kernel import event as lifecycle
from substrate.kernel.constants import (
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
    InvalidReason,
    RunFailureReason,
)
from substrate.kernel.encoding import canonical_bytes
from substrate.kernel.event import ProducerRef

# A representative subject Producer, as both the hand-built dict the emit sites pass and
# the ProducerRef the Struct fields on. parent=None exercises the null-parent wire form.
_REF_DICT = {"kind": "answer", "instance": "01JABCDEFGHJKMNPQRSTVWX000", "parent": None}
_REF = ProducerRef(kind="answer", instance="01JABCDEFGHJKMNPQRSTVWX000", parent=None)
_HASH = "sha256:" + "ab" * 32
_BLOB = {"$blob": "sha256:" + "cd" * 32, "bytes": 1048577}


def _manifest() -> dict[str, object]:
    # The shape runtime._manifest returns (trimmed but structurally faithful: nested dicts,
    # a null baseline is also legal but here a populated one).
    return {
        "run_id": "01JRUNDEFGHJKMNPQRSTVWX000",
        "topology": {
            "producer_kinds": [{"kind": "answer", "schema_version": 1, "schemas": {}}],
            "triggers": [],
            "routes": [],
            "views": ["candidates"],
            "policies": ["quiescence"],
            "exports": {},
        },
        "baseline": None,
        "config": {
            "fsync": "Batched",
            "admission": 1024,
            "budget_us": 100,
            "hysteresis_k": 3,
            "replay_ceiling": 2,
            "vocab_version": "0.4",
        },
    }


# (label, wire_kind, today's dict, the Struct) — one entry per emit-site variant. Every
# one of the twelve LIFECYCLE_KINDS appears at least once.
_CASES: list[tuple[str, str, dict[str, object], msgspec.Struct]] = [
    # ── RunStarted ───────────────────────────────────────────────────────────────
    (
        "RunStarted/unnamed",
        RUN_STARTED,
        _manifest(),
        lifecycle.RunStarted(**_manifest()),  # type: ignore[arg-type]
    ),
    (
        "RunStarted/named",
        RUN_STARTED,
        {**_manifest(), "name": "nightly"},
        lifecycle.RunStarted(**_manifest(), name="nightly"),  # type: ignore[arg-type]
    ),
    # ── TriggerFired ─────────────────────────────────────────────────────────────
    (
        "TriggerFired/inline",
        TRIGGER_FIRED,
        {
            "trigger_id": "adjudicate-on-candidate",
            "firing_key": None,
            "factory": "adjudicate",
            "instance": "01JTRIGINSTANCE0000000000",
            "resolved_input": {"candidates": ["a", "b", "c"]},
            "input_sha256": _HASH,
        },
        lifecycle.TriggerFired(
            trigger_id="adjudicate-on-candidate",
            firing_key=None,
            factory="adjudicate",
            instance="01JTRIGINSTANCE0000000000",
            resolved_input={"candidates": ["a", "b", "c"]},
            input_sha256=_HASH,
        ),
    ),
    (
        "TriggerFired/blob",
        TRIGGER_FIRED,
        {
            "trigger_id": "adjudicate-on-candidate",
            "firing_key": "perkey-value",
            "factory": "adjudicate",
            "instance": "01JTRIGINSTANCE0000000000",
            "input_blob": _BLOB,
            "input_sha256": _HASH,
        },
        lifecycle.TriggerFired(
            trigger_id="adjudicate-on-candidate",
            firing_key="perkey-value",
            factory="adjudicate",
            instance="01JTRIGINSTANCE0000000000",
            input_blob=_BLOB,
            input_sha256=_HASH,
        ),
    ),
    # ── InputBuildFailed ─────────────────────────────────────────────────────────
    (
        "InputBuildFailed/trigger",
        INPUT_BUILD_FAILED,
        {"trigger_id": "__initial__", "firing_key": "__initial__", "error": "InputTypeError: ..."},
        lifecycle.InputBuildFailed(
            trigger_id="__initial__", firing_key="__initial__", error="InputTypeError: ..."
        ),
    ),
    (
        "InputBuildFailed/route",
        INPUT_BUILD_FAILED,
        {"route_id": "failure-on-producerfailed", "firing_key": None, "error": "ValueError: x"},
        lifecycle.InputBuildFailed(
            route_id="failure-on-producerfailed", firing_key=None, error="ValueError: x"
        ),
    ),
    # ── ProducerStarted ──────────────────────────────────────────────────────────
    (
        "ProducerStarted",
        PRODUCER_STARTED,
        {"producer": _REF_DICT},
        lifecycle.ProducerStarted(producer=_REF),
    ),
    # ── ProducerEmittedInvalidEvent ──────────────────────────────────────────────
    (
        "ProducerEmittedInvalidEvent/unknown",
        PRODUCER_EMITTED_INVALID,
        {"reason": InvalidReason.UNKNOWN_KIND, "raw_payload": {"x": 1}, "producer": _REF_DICT},
        lifecycle.ProducerEmittedInvalidEvent(
            reason=InvalidReason.UNKNOWN_KIND, raw_payload={"x": 1}, producer=_REF
        ),
    ),
    (
        "ProducerEmittedInvalidEvent/at_path",
        PRODUCER_EMITTED_INVALID,
        {
            "reason": InvalidReason.NON_CANONICAL_VALUE,
            "raw_payload": {"n": "9999999999999999999999"},
            "producer": _REF_DICT,
            "at_path": "$.n",
        },
        lifecycle.ProducerEmittedInvalidEvent(
            reason=InvalidReason.NON_CANONICAL_VALUE,
            raw_payload={"n": "9999999999999999999999"},
            producer=_REF,
            at_path="$.n",
        ),
    ),
    # ── ProducerCompleted ────────────────────────────────────────────────────────
    (
        "ProducerCompleted",
        PRODUCER_COMPLETED,
        {"producer": _REF_DICT},
        lifecycle.ProducerCompleted(producer=_REF),
    ),
    # ── ProducerFailed ───────────────────────────────────────────────────────────
    (
        "ProducerFailed/plain",
        PRODUCER_FAILED,
        {"producer": _REF_DICT, "error": "RuntimeError: boom"},
        lifecycle.ProducerFailed(producer=_REF, error="RuntimeError: boom"),
    ),
    (
        "ProducerFailed/inner_run_id",
        PRODUCER_FAILED,
        {
            "producer": _REF_DICT,
            "error": "EmbeddedRunFailed",
            "inner_run_id": "01JINNER000000000000000000",
        },
        lifecycle.ProducerFailed(
            producer=_REF, error="EmbeddedRunFailed", inner_run_id="01JINNER000000000000000000"
        ),
    ),
    (
        "ProducerFailed/budget",
        PRODUCER_FAILED,
        {
            "producer": _REF_DICT,
            "error": "budget_exceeded",
            "budget_exceeded": {
                "axis": "wall_seconds",
                "limit": 30.0,
                "reason": "per-instance grade budget",
            },
        },
        lifecycle.ProducerFailed(
            producer=_REF,
            error="budget_exceeded",
            budget_exceeded={
                "axis": "wall_seconds",
                "limit": 30.0,
                "reason": "per-instance grade budget",
            },
        ),
    ),
    # ── ProducerCancelled ────────────────────────────────────────────────────────
    (
        "ProducerCancelled/bare",
        PRODUCER_CANCELLED,
        {"producer": _REF_DICT},
        lifecycle.ProducerCancelled(producer=_REF),
    ),
    (
        "ProducerCancelled/policy",
        PRODUCER_CANCELLED,
        {"producer": _REF_DICT, "cause": "policy", "caller": "cancel_all_others"},
        lifecycle.ProducerCancelled(producer=_REF, cause="policy", caller="cancel_all_others"),
    ),
    # ── InjectionApplied ─────────────────────────────────────────────────────────
    (
        "InjectionApplied",
        INJECTION_APPLIED,
        {
            "route_id": "failure-on-producerfailed",
            "target_input_slot": "failure",
            "message_sha256": _HASH,
        },
        lifecycle.InjectionApplied(
            route_id="failure-on-producerfailed", target_input_slot="failure", message_sha256=_HASH
        ),
    ),
    # ── PredicateQuarantined ─────────────────────────────────────────────────────
    (
        "PredicateQuarantined/budget",
        PREDICATE_QUARANTINED,
        {
            "predicate_id": "adjudicate-on-candidate",
            "trigger_id": "adjudicate-on-candidate",
            "reason": "budget",
            "measured_us": 141.0,
            "k": 3,
        },
        lifecycle.PredicateQuarantined(
            predicate_id="adjudicate-on-candidate",
            trigger_id="adjudicate-on-candidate",
            reason="budget",
            measured_us=141.0,
            k=3,
        ),
    ),
    (
        "PredicateQuarantined/exception",
        PREDICATE_QUARANTINED,
        {
            "predicate_id": "adjudicate-on-candidate",
            "trigger_id": "adjudicate-on-candidate",
            "reason": "exception",
            "measured_us": 0.0,
            "k": 3,
            "error": "KeyError: 'candidates'",
        },
        lifecycle.PredicateQuarantined(
            predicate_id="adjudicate-on-candidate",
            trigger_id="adjudicate-on-candidate",
            reason="exception",
            measured_us=0.0,
            k=3,
            error="KeyError: 'candidates'",
        ),
    ),
    # ── TerminationMatched ───────────────────────────────────────────────────────
    (
        "TerminationMatched/finalise",
        TERMINATION_MATCHED,
        {"policy": "quiescence", "decision": "finalise-run"},
        lifecycle.TerminationMatched(policy="quiescence", decision="finalise-run"),
    ),
    (
        "TerminationMatched/pause",
        TERMINATION_MATCHED,
        {
            "policy": "pause-await-input",
            "decision": "pause-await-input",
            "resume_condition": {"kind": "UserMessage"},
        },
        lifecycle.TerminationMatched(
            policy="pause-await-input",
            decision="pause-await-input",
            resume_condition={"kind": "UserMessage"},
        ),
    ),
    # ── RunFinalised ─────────────────────────────────────────────────────────────
    (
        "RunFinalised/empty",
        RUN_FINALISED,
        {},
        lifecycle.RunFinalised(),
    ),
    (
        "RunFinalised/finalisation_payload",
        RUN_FINALISED,
        {"finalisation_payload": {"answer": "b"}},
        lifecycle.RunFinalised(finalisation_payload={"answer": "b"}),
    ),
    (
        "RunFinalised/view_failure",
        RUN_FINALISED,
        {
            "reason": RunFailureReason.VIEW_FAILURE,
            "view": "candidates",
            "seq": 1247,
            "error": "ValueError: bad fold",
        },
        lifecycle.RunFinalised(
            reason=RunFailureReason.VIEW_FAILURE,
            view="candidates",
            seq=1247,
            error="ValueError: bad fold",
        ),
    ),
    (
        "RunFinalised/stuck_quiescent",
        RUN_FINALISED,
        {
            "reason": RunFailureReason.STUCK_QUIESCENT,
            "policy": "all-completed",
            "error": "RunStuckQuiescent: ...",
        },
        lifecycle.RunFinalised(
            reason=RunFailureReason.STUCK_QUIESCENT,
            policy="all-completed",
            error="RunStuckQuiescent: ...",
        ),
    ),
]


@pytest.mark.parametrize("label,wire_kind,today_dict,struct", _CASES, ids=[c[0] for c in _CASES])
def test_struct_encodes_byte_identical_to_dict(
    label: str, wire_kind: str, today_dict: dict[str, object], struct: msgspec.Struct
) -> None:
    """Each lifecycle Struct encodes to the byte-identical JSON of today's dict literal."""
    dict_bytes = canonical_bytes(today_dict)
    struct_bytes = canonical_bytes(struct)
    assert struct_bytes == dict_bytes, (
        f"{label}: bytes differ\n  dict  : {dict_bytes!r}\n  struct: {struct_bytes!r}"
    )
    # The Struct names the reserved wire kind it stands for.
    assert type(struct).wire_kind == wire_kind  # type: ignore[attr-defined]


def test_twelve_byte_equalities_shown(capsys: pytest.CaptureFixture[str]) -> None:
    """The twelve per-kind results, one line each — the observation contract's shown proof.
    One representative case per kind; every LIFECYCLE_KIND is covered."""
    by_kind: dict[str, tuple[str, dict[str, object], msgspec.Struct]] = {}
    for label, wire_kind, today_dict, struct in _CASES:
        by_kind.setdefault(wire_kind, (label, today_dict, struct))
    assert set(by_kind) == set(LIFECYCLE_KINDS), "every lifecycle kind must have a case"
    assert len(by_kind) == 12
    for kind in LIFECYCLE_KINDS:
        label, today_dict, struct = by_kind[kind]
        equal = canonical_bytes(struct) == canonical_bytes(today_dict)
        print(f"{'OK ' if equal else 'XX '}{kind:<40} [{label}]")
        assert equal


def test_one_struct_per_lifecycle_kind() -> None:
    """Exactly twelve Structs, one per LIFECYCLE_KIND, each naming its wire kind, each frozen."""
    assert set(lifecycle.LIFECYCLE_STRUCT_BY_KIND) == set(LIFECYCLE_KINDS)
    assert len(lifecycle.LIFECYCLE_STRUCT_BY_KIND) == 12
    for kind, struct_type in lifecycle.LIFECYCLE_STRUCT_BY_KIND.items():
        assert struct_type.wire_kind == kind  # type: ignore[attr-defined]
        assert struct_type.__struct_config__.frozen


def test_unset_keeps_resolved_input_as_the_record_has_it() -> None:
    """The UNSET case. `omit_defaults=True` (the design paper's config) drops a field that
    equals its default. With `resolved_input` defaulting to UNSET:

    - absent (the blob path): today's dict has no `resolved_input`; the Struct leaves it UNSET,
      which msgspec omits — byte-identical.
    - null (the inline-None path): today's dict has `resolved_input: null`; the Struct sets it to
      None, which is NOT the UNSET default, so msgspec keeps the null — byte-identical.

    A `None` default would instead be dropped by `omit_defaults` exactly on the inline-null path
    (None equals the default), silently losing a field the record carries. That divergence is
    asserted below, which is why the default is UNSET and not None."""
    # absent: UNSET keeps the field off the wire.
    absent_dict = {
        "trigger_id": "t",
        "firing_key": None,
        "factory": "f",
        "instance": "01JX",
        "input_blob": _BLOB,
        "input_sha256": _HASH,
    }
    absent_struct = lifecycle.TriggerFired(
        trigger_id="t",
        firing_key=None,
        factory="f",
        instance="01JX",
        input_blob=_BLOB,
        input_sha256=_HASH,
    )
    assert b"resolved_input" not in canonical_bytes(absent_struct)
    assert canonical_bytes(absent_struct) == canonical_bytes(absent_dict)

    # null: UNSET default is not matched by an explicit None, so the null stays on the wire.
    null_dict = {
        "trigger_id": "t",
        "firing_key": None,
        "factory": "f",
        "instance": "01JX",
        "resolved_input": None,
        "input_sha256": _HASH,
    }
    null_struct = lifecycle.TriggerFired(
        trigger_id="t",
        firing_key=None,
        factory="f",
        instance="01JX",
        resolved_input=None,
        input_sha256=_HASH,
    )
    assert b"resolved_input" in canonical_bytes(null_struct)
    assert canonical_bytes(null_struct) == canonical_bytes(null_dict)

    # The trap: a None default under omit_defaults drops the legitimately-null field.
    class _TriggerFiredNoneDefault(msgspec.Struct, frozen=True, omit_defaults=True):
        trigger_id: str
        firing_key: object
        factory: str
        instance: str
        input_sha256: str
        resolved_input: object = None

    none_default = _TriggerFiredNoneDefault(
        trigger_id="t",
        firing_key=None,
        factory="f",
        instance="01JX",
        resolved_input=None,
        input_sha256=_HASH,
    )
    assert b"resolved_input" not in canonical_bytes(none_default)
    assert canonical_bytes(none_default) != canonical_bytes(null_dict)
