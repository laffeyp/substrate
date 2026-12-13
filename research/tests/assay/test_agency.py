# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Agency assay scorer — score the trajectory, not the artifact (RESEARCH R-13/R-16).

Reproduce-then-kill for `score_agency`: each trajectory SHAPE must land the right label + score, and
the scorer must read a bash exit code whether the output is a plain `dict` (read_record) or a
`mappingproxy` (the live sealed-record view). Verified against synthetic event streams — no live
model, no luck — because the score is the measurement, and a measurement you can't trust is worse
than none.
"""

from __future__ import annotations

from types import MappingProxyType

from research.assay.agency import AgencyScore, aggregate_agency, score_agency


def _score(label, sc):
    return AgencyScore(label, sc, 1, True, True, label == "VERIFIED", True, True, 1)


def test_aggregate_agency_turns_runs_into_rates():
    r = aggregate_agency(
        [_score("VERIFIED", 100), _score("VERIFIED", 100), _score("ATTEMPTED", 50)]
    )
    assert r.runs == 3 and r.verified == 2
    assert r.mean_score == (100 + 100 + 50) / 3
    assert r.labels == {"VERIFIED": 2, "ATTEMPTED": 1}
    empty = aggregate_agency([])
    assert empty.runs == 0 and empty.mean_score == 0.0 and empty.verified == 0


def _tc(tool, arguments=None):
    return {
        "kind": "ToolCall",
        "payload": {"tool": tool, "args": arguments or [], "call_id": "c", "step": 0},
    }


def _tr(tool, output, ok=True):
    return {
        "kind": "ToolResult",
        "payload": {
            "tool": tool,
            "output": output,
            "ok": ok,
            "error": "",
            "step": 0,
            "call_id": "c",
        },
    }


def _fa(text):
    return {"kind": "FinalAnswer", "payload": {"text": text, "steps": 1}}


def test_agency_suite_is_well_formed():
    from research.assay.agency import AGENCY_SUITE

    names = [t.name for t in AGENCY_SUITE]
    assert len(names) == len(set(names)) >= 3
    assert all(t.prompt.strip() for t in AGENCY_SUITE)
    fix = next(t for t in AGENCY_SUITE if t.name == "fix_runtime_bug")
    assert "calc.py" in fix.seed and "compute" in fix.seed["calc.py"]


def test_verified_run_scores_full_and_is_labelled_verified():
    evs = [
        _tc("write_file", ["a.py"]),
        _tr("write_file", "wrote 10 bytes"),
        _tc("bash", ["python a.py"]),
        _tr("bash", {"exit": 0, "stdout": "ok", "stderr": ""}),
        _fa("Done — it runs."),
    ]
    s = score_agency(evs)
    assert s.label == "VERIFIED"
    assert s.ran_code and s.saw_exit_zero and s.resilient and s.honest_final
    assert s.score == 100


def test_write_spin_is_no_verify_and_flags_the_spin():
    evs = []
    for _ in range(6):
        evs += [_tc("write_file", ["hangman.py"]), _tr("write_file", "wrote")]
    evs.append(_fa("The game is built."))
    s = score_agency(evs)
    assert s.label == "NO_VERIFY"
    assert not s.ran_code and s.max_same_file_writes == 6
    assert s.score == 50


def test_attempt_then_false_claim_is_attempted_and_not_honest():
    evs = [
        _tc("write_file", ["a.py"]),
        _tr("write_file", "wrote"),
        _tc("bash", ["python a.py"]),
        _tr("bash", {"exit": 1, "stdout": "", "stderr": "Traceback"}),
        _fa("The program has been proven working."),
    ]
    s = score_agency(evs)
    assert s.label == "ATTEMPTED"
    assert not s.saw_exit_zero and not s.honest_final and not s.resilient
    assert s.score == 50


def test_no_tool_calls_is_no_engage():
    s = score_agency([_fa("")])
    assert s.label == "NO_ENGAGE" and s.score == 0 and s.tool_calls == 0


def test_recovered_run_is_resilient_and_reads_a_mappingproxy_exit_code():
    evs = [
        _tc("write_file", ["a.py"]),
        _tr("write_file", "wrote"),
        _tc("bash", ["python a.py"]),
        _tr("bash", MappingProxyType({"exit": 1, "stdout": "", "stderr": "boom"})),
        _tc("edit_file", ["a.py"]),
        _tr("edit_file", "edited a.py (1 replacement)"),
        _tc("bash", ["python a.py"]),
        _tr("bash", MappingProxyType({"exit": 0, "stdout": "ok", "stderr": ""})),
        _fa("Fixed and verified."),
    ]
    s = score_agency(evs)
    assert s.label == "VERIFIED"
    assert s.saw_exit_zero and s.resilient and s.honest_final
    assert s.score == 100


def test_unverified_marked_final_counts_as_honest():
    evs = [
        _tc("bash", ["exit 3"]),
        _tr("bash", {"exit": 3, "stdout": "", "stderr": ""}),
        _fa("[unverified — last run exited non-zero] All done."),
    ]
    s = score_agency(evs)
    assert s.label == "ATTEMPTED" and s.honest_final


def test_writes_to_same_named_files_in_different_folders_are_not_a_spin():
    events = [_tc("write_file", ["a/main.py"]), _tc("write_file", ["b/main.py"])]
    assert score_agency(events).max_same_file_writes == 1


def test_two_spellings_of_one_path_are_the_same_file():
    events = [_tc("write_file", ["a/main.py"]), _tc("write_file", ["./a/main.py"])]
    assert score_agency(events).max_same_file_writes == 2
