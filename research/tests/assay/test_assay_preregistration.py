# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Pre-registration gate for confirmatory assay runs — sprint 151.

Pins the three checks the gate enforces (presence, arms match, comparator) and the
`arms_fingerprint` canonical form. A pre-reg that trips any check must raise
`PreregistrationViolation` with a routable `reason` — the runner never sees a partial or silent
failure that would let a confirmatory run start against a stale or missing pre-reg.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from research.assay.preregistration import (
    ARM_PARAM_KEYS,
    REQUIRED_COMPARATOR_FIELDS,
    Preregistration,
    PreregistrationViolation,
    arms_fingerprint,
    check_arms_match,
    fingerprint,
    guard,
    load_preregistration,
)
from research.assay.suite import BASELINE, FULL, Arm


def _stub_arm(name: str, role: str = FULL) -> Arm:

    def _build(_case):  # type: ignore[no-untyped-def]
        raise NotImplementedError("stub for gate tests")

    return Arm(name=name, role=role, build=_build)


def _write_preg(
    tmp_path: Path,
    *,
    arms_hash: str = "abc123def456",
    comparator: dict | None = None,
    extra: dict | None = None,
) -> Path:
    body = {
        "arms_hash": arms_hash,
        "comparator": comparator
        if comparator is not None
        else {
            "source": "Agentless + GPT-4o (Xia et al. 2024)",
            "split": "SWE-bench Lite",
            "model": "gpt-4o-2024-08-06",
            "resolve_rate": 0.278,
        },
        **(extra or {}),
    }
    p = tmp_path / "run.preg.json"
    p.write_text(json.dumps(body, indent=2, sort_keys=True))
    return p


def test_arms_fingerprint_is_order_independent_and_stable():
    a, b, c = _stub_arm("alpha"), _stub_arm("bravo", role=BASELINE), _stub_arm("charlie")
    hash1 = arms_fingerprint([a, b, c])
    hash2 = arms_fingerprint([c, b, a])
    assert hash1 == hash2
    assert len(hash1) == 12


def test_arms_fingerprint_changes_when_role_changes():
    full = arms_fingerprint([_stub_arm("solver", role=FULL)])
    baseline = arms_fingerprint([_stub_arm("solver", role=BASELINE)])
    assert full != baseline


def test_arms_fingerprint_changes_when_arm_added_or_dropped():
    solo = arms_fingerprint([_stub_arm("solver")])
    duo = arms_fingerprint([_stub_arm("solver"), _stub_arm("agentic")])
    assert solo != duo


def test_missing_preg_file_raises_missing_file(tmp_path):
    with pytest.raises(PreregistrationViolation) as excinfo:
        load_preregistration(tmp_path / "does_not_exist.preg.json")
    assert excinfo.value.reason == "missing_file"


def test_malformed_json_raises_not_json(tmp_path):
    p = tmp_path / "bad.preg.json"
    p.write_text("{ not: valid json,")
    with pytest.raises(PreregistrationViolation) as excinfo:
        load_preregistration(p)
    assert excinfo.value.reason == "not_json"


def test_missing_arms_hash_raises(tmp_path):
    p = tmp_path / "noarms.preg.json"
    p.write_text(json.dumps({"comparator": {}}))
    with pytest.raises(PreregistrationViolation) as excinfo:
        load_preregistration(p)
    assert excinfo.value.reason == "arms_mismatch"


def test_missing_comparator_raises_missing_comparator(tmp_path):
    p = tmp_path / "no_comp.preg.json"
    p.write_text(json.dumps({"arms_hash": "abc"}))
    with pytest.raises(PreregistrationViolation) as excinfo:
        load_preregistration(p)
    assert excinfo.value.reason == "missing_comparator"


def test_comparator_missing_required_field_raises_malformed(tmp_path):
    for field in REQUIRED_COMPARATOR_FIELDS:
        comp = {
            "source": "x",
            "split": "y",
            "model": "z",
            "resolve_rate": 0.5,
        }
        del comp[field]
        p = _write_preg(tmp_path, comparator=comp)
        with pytest.raises(PreregistrationViolation) as excinfo:
            load_preregistration(p)
        assert excinfo.value.reason == "malformed_comparator"
        assert field in excinfo.value.detail


def test_comparator_resolve_rate_out_of_range_raises_malformed(tmp_path):
    for bad in (-0.1, 1.1, "seventy-eight percent"):
        p = _write_preg(
            tmp_path,
            comparator={
                "source": "s",
                "split": "sp",
                "model": "m",
                "resolve_rate": bad,
            },
        )
        with pytest.raises(PreregistrationViolation) as excinfo:
            load_preregistration(p)
        assert excinfo.value.reason == "malformed_comparator"


def test_load_preregistration_returns_the_parsed_object(tmp_path):
    p = _write_preg(tmp_path, arms_hash="deadbeef1234")
    pre = load_preregistration(p)
    assert isinstance(pre, Preregistration)
    assert pre.arms_hash == "deadbeef1234"
    assert pre.comparator["source"].startswith("Agentless")
    assert pre.comparator["resolve_rate"] == 0.278
    assert pre.raw["arms_hash"] == "deadbeef1234"


def test_check_arms_match_accepts_the_correct_hash(tmp_path):
    arms = [_stub_arm("solver"), _stub_arm("baseline", role=BASELINE)]
    correct_hash = arms_fingerprint(arms)
    p = _write_preg(tmp_path, arms_hash=correct_hash)
    pre = load_preregistration(p)
    check_arms_match(pre, arms)


def test_check_arms_match_rejects_wrong_hash(tmp_path):
    arms = [_stub_arm("solver")]
    p = _write_preg(tmp_path, arms_hash="wrong_hash_00")
    pre = load_preregistration(p)
    with pytest.raises(PreregistrationViolation) as excinfo:
        check_arms_match(pre, arms)
    assert excinfo.value.reason == "arms_mismatch"


def test_guard_one_call_load_and_check(tmp_path):
    arms = [_stub_arm("solver"), _stub_arm("agentic", role=BASELINE)]
    p = _write_preg(tmp_path, arms_hash=arms_fingerprint(arms))
    pre = guard(p, arms)
    assert pre.comparator["model"] == "gpt-4o-2024-08-06"


def test_guard_refuses_when_arms_drift(tmp_path):
    p = _write_preg(tmp_path, arms_hash=arms_fingerprint([_stub_arm("solo")]))
    with pytest.raises(PreregistrationViolation, match="arms_mismatch"):
        guard(p, [_stub_arm("solo"), _stub_arm("also_solo")])


def test_preregistration_violation_is_a_valueerror():
    exc = PreregistrationViolation("path", "arms_mismatch", "detail")
    assert isinstance(exc, ValueError)


def test_arms_fingerprint_changes_when_arm_params_change():
    arms = [_stub_arm("solver")]
    hash_n3 = arms_fingerprint(
        arms, params_by_arm={"solver": {"models": ["m1"], "n": 3, "max_rounds": 2}}
    )
    hash_n5 = arms_fingerprint(
        arms, params_by_arm={"solver": {"models": ["m1"], "n": 5, "max_rounds": 2}}
    )
    hash_models = arms_fingerprint(
        arms, params_by_arm={"solver": {"models": ["m2"], "n": 3, "max_rounds": 2}}
    )
    hash_rounds = arms_fingerprint(
        arms, params_by_arm={"solver": {"models": ["m1"], "n": 3, "max_rounds": 4}}
    )
    assert len({hash_n3, hash_n5, hash_models, hash_rounds}) == 4
    hash_n3_again = arms_fingerprint(
        arms, params_by_arm={"solver": {"models": ["m1"], "n": 3, "max_rounds": 2}}
    )
    assert hash_n3 == hash_n3_again


def test_arms_fingerprint_is_order_independent_on_models_list():
    arms = [_stub_arm("solver")]
    a = arms_fingerprint(arms, params_by_arm={"solver": {"models": ["m1", "m2", "m3"], "n": 3}})
    b = arms_fingerprint(arms, params_by_arm={"solver": {"models": ["m3", "m1", "m2"], "n": 3}})
    assert a == b


def test_arms_fingerprint_omitting_params_matches_older_shape():
    arms = [_stub_arm("solver")]
    no_params = arms_fingerprint(arms)
    empty_params = arms_fingerprint(arms, params_by_arm={})
    assert no_params == empty_params


def test_guard_rejects_reroll_of_arm_params_via_params_by_arm():
    import tempfile

    arm = _stub_arm("solver")
    locked_hash = arms_fingerprint([arm], params_by_arm={"solver": {"models": ["m1"], "n": 3}})
    with tempfile.TemporaryDirectory() as td:
        p = _write_preg(Path(td), arms_hash=locked_hash)
        with pytest.raises(PreregistrationViolation, match="arms_mismatch"):
            guard(p, [arm], params_by_arm={"solver": {"models": ["m1"], "n": 5}})
        pre = guard(p, [arm], params_by_arm={"solver": {"models": ["m1"], "n": 3}})
        assert pre.arms_hash == locked_hash


def test_fingerprint_matches_bare_json_dumps_bytes():
    import hashlib
    import json as _json

    for cfg in [
        {"models": ["m1", "m2"], "n": 3, "margin": 0.10},
        {"assay_kind": "swebench", "arm_name": "solver", "role": "full"},
        {"nested": {"a": 1, "b": [1, 2, 3]}, "top": "value"},
    ]:
        expected = hashlib.sha256(_json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:12]
        assert fingerprint(cfg) == expected


def test_arms_fingerprint_raises_on_stale_params_by_arm_key():
    arm = _stub_arm("solver")
    with pytest.raises(ValueError, match="params_by_arm has keys with no matching arm"):
        arms_fingerprint([arm], params_by_arm={"solver_OLD_NAME": {"n": 3}})
    with pytest.raises(ValueError, match="solver_OLD_NAME"):
        arms_fingerprint([arm], params_by_arm={"solver": {"n": 3}, "solver_OLD_NAME": {"n": 5}})


def test_check_arms_match_raises_on_stale_params_via_guard():
    import tempfile

    arm = _stub_arm("solver")
    correct = arms_fingerprint([arm])
    with tempfile.TemporaryDirectory() as td:
        p = _write_preg(Path(td), arms_hash=correct)
        with pytest.raises(ValueError, match="no matching arm"):
            guard(p, [arm], params_by_arm={"the_arm_i_meant_to_pass_params_for": {"n": 3}})


def test_arm_param_keys_constant_names_the_reroll_surface():
    assert ARM_PARAM_KEYS == ("models", "n", "max_rounds")


def test_graded_rate_floor_defaults_to_one_when_absent(tmp_path):
    p = _write_preg(tmp_path)
    pre = load_preregistration(p)
    assert pre.graded_rate_floor == 1.0


def test_graded_rate_floor_parses_from_json(tmp_path):
    p = _write_preg(tmp_path, extra={"graded_rate_floor": 0.8})
    pre = load_preregistration(p)
    assert pre.graded_rate_floor == 0.8


def test_graded_rate_floor_out_of_range_raises(tmp_path):
    for bad_value in (-0.1, 1.1, 2.0):
        p = _write_preg(tmp_path, extra={"graded_rate_floor": bad_value})
        with pytest.raises(PreregistrationViolation) as excinfo:
            load_preregistration(p)
        assert excinfo.value.reason == "malformed_graded_rate_floor", (
            f"expected malformed_graded_rate_floor for value {bad_value}, "
            f"got {excinfo.value.reason}"
        )


def test_graded_rate_floor_non_number_raises(tmp_path):
    p = _write_preg(tmp_path, extra={"graded_rate_floor": "80%"})
    with pytest.raises(PreregistrationViolation) as excinfo:
        load_preregistration(p)
    assert excinfo.value.reason == "malformed_graded_rate_floor"
