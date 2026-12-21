# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a cells file rebuilds its suite and report for the coding and SWE-bench kinds."""

from __future__ import annotations

import json
from pathlib import Path

import msgspec
import pytest

from research.assay.cells import (
    caseresult_from_row,
    report_from_cells,
    suite_from_meta,
    write_report_file,
)
from research.assay.coding_problems import coding_problem_bank
from research.assay.preregistration import fingerprint
from research.tests.assay.case_results import finished_run
from substrate_assays.assay_format import (
    CODING_ASSAY_KIND,
    SWEBENCH_ASSAY_KIND,
    read_cases_sidecar,
    read_report,
    report_path,
)


def _write_run(cells: Path, configuration: dict, rows: list[dict], sidecar: list[dict]) -> Path:
    marks = {"config_fp": fingerprint(configuration), "run_id": "test-run"}
    cells.write_text("".join(json.dumps({**row, **marks}) + "\n" for row in rows))
    cells.with_suffix(".meta.json").write_text(json.dumps({**configuration, **marks}))
    if sidecar:
        cells.with_suffix(".cases.json").write_text(json.dumps(sidecar))
    return cells


def _write_swebench_fixture(tmp_path: Path, *, arm: str = "swebench_solver") -> Path:
    cfg = {
        "assay_kind": SWEBENCH_ASSAY_KIND,
        "arm_name": arm,
        "role": "full",
        "control_arm": arm,
        "models": ["stub-model"],
        "n": 3,
        "margin": 0.10,
        "pass_k": 1,
        "dataset": "princeton-nlp/SWE-bench_Lite",
        "split": "test",
    }
    rows = [
        {
            "arm": arm,
            "role": "full",
            "case_id": "pallets_1776_flask-4045",
            "trial": 0,
            "passed": True,
            "elapsed_ms": 1000,
            "source": "run",
        },
        {
            "arm": arm,
            "role": "full",
            "case_id": "astropy_1776_astropy-12907",
            "trial": 0,
            "passed": False,
            "elapsed_ms": 2000,
            "source": "run",
        },
    ]
    sidecar = [
        {
            "case_id": "pallets_1776_flask-4045",
            "instance_id": "pallets__flask-4045",
            "repo": "pallets/flask",
            "base_commit": "abc123",
            "version": "2.0",
            "image": "sweb.eval.x86_64.pallets_1776_flask-4045:latest",
            "regression_files": ["tests/test_blueprints.py"],
            "exclude": ["tests/test_basic.py"],
            "passed_at_base": ["test_a", "test_b"],
        },
        {
            "case_id": "astropy_1776_astropy-12907",
            "instance_id": "astropy__astropy-12907",
            "repo": "astropy/astropy",
            "base_commit": "def456",
            "version": "5.0",
            "image": "sweb.eval.x86_64.astropy_1776_astropy-12907:latest",
            "regression_files": ["astropy/modeling/tests/test_separable.py"],
            "exclude": ["astropy/modeling/tests/test_grade.py"],
            "passed_at_base": ["test_c"],
        },
    ]
    return _write_run(tmp_path / "swebench_cells.jsonl", cfg, rows, sidecar)


def test_default_assay_kind_is_coding_backwards_compatible():
    suite = suite_from_meta({})
    assert suite.name.startswith("coding")


def test_swebench_kind_reconstructs_from_sidecar():
    meta = {
        "assay_kind": SWEBENCH_ASSAY_KIND,
        "arm_name": "swebench_solver",
        "control_arm": "swebench_solver",
        "margin": 0.10,
    }
    sidecar = [
        {"case_id": "case_a", "instance_id": "pallets__flask-4045"},
        {"case_id": "case_b", "instance_id": "astropy__astropy-12907"},
    ]
    rows = [
        {"arm": "swebench_solver", "role": "full", "case_id": "case_a"},
        {"arm": "swebench_solver", "role": "full", "case_id": "case_b"},
    ]
    suite = suite_from_meta(meta, rows=rows, cases_sidecar=sidecar)
    assert suite.name == "swebench"
    assert [c.case_id for c in suite.cases] == ["case_a", "case_b"]
    assert suite.cases[0].ground_truth == {"instance_id": "pallets__flask-4045"}
    assert suite.control_arm == "swebench_solver"
    assert len(suite.arms) == 1
    assert suite.arms[0].name == "swebench_solver"


def test_swebench_kind_falls_back_to_rows_when_sidecar_missing():
    meta = {"assay_kind": SWEBENCH_ASSAY_KIND, "arm_name": "swebench_solver"}
    rows = [
        {"arm": "swebench_solver", "role": "full", "case_id": "case_a"},
        {"arm": "swebench_solver", "role": "full", "case_id": "case_b"},
    ]
    suite = suite_from_meta(meta, rows=rows, cases_sidecar=[])
    assert [c.case_id for c in suite.cases] == ["case_a", "case_b"]
    assert suite.cases[0].ground_truth == {"instance_id": "case_a"}


def test_swebench_kind_reconstructs_multiple_arms_from_rows():
    meta = {
        "assay_kind": SWEBENCH_ASSAY_KIND,
        "arm_name": "single_draft_baseline",
        "control_arm": "single_draft_baseline",
    }
    rows = [
        {"arm": "single_draft_baseline", "role": "baseline", "case_id": "case_a"},
        {"arm": "n_drafts_repair", "role": "full", "case_id": "case_a"},
        {"arm": "n_drafts_repair", "role": "full", "case_id": "case_b"},
    ]
    suite = suite_from_meta(meta, rows=rows, cases_sidecar=[])
    arm_names = {a.name for a in suite.arms}
    assert arm_names == {"single_draft_baseline", "n_drafts_repair"}
    assert suite.control_arm == "single_draft_baseline"


def test_unknown_assay_kind_raises_rather_than_silently_defaulting():
    with pytest.raises(ValueError, match="unknown assay_kind"):
        suite_from_meta({"assay_kind": "not-a-real-kind"})


def test_report_from_cells_dispatches_swebench_end_to_end(tmp_path):
    cells = _write_swebench_fixture(tmp_path)
    report, meta = report_from_cells(cells)
    assert report.suite == "swebench"
    assert report.control_arm == "swebench_solver"
    assert meta["_provenance"] == "verified"
    (arm_report,) = report.arms
    assert arm_report.arm == "swebench_solver"
    assert arm_report.n_cases == 2
    assert arm_report.passes == 1
    assert arm_report.pass_rate == pytest.approx(0.5)


def test_write_report_file_round_trips_through_read_report(tmp_path):
    cells = _write_swebench_fixture(tmp_path)
    assert read_report(cells) is None
    report, meta = write_report_file(cells)
    stored = read_report(cells)
    assert stored is not None
    assert stored["meta"] == meta
    assert stored["report"] == json.loads(json.dumps(msgspec.to_builtins(report)))


def test_report_path_follows_the_cells_file_layout(tmp_path):
    assert report_path(tmp_path / "cells.jsonl") == tmp_path / "report.json"
    assert report_path(tmp_path / "coding_cells.jsonl") == tmp_path / "coding_cells.report.json"
    assert report_path(tmp_path / "other.jsonl") != report_path(tmp_path / "coding_cells.jsonl")


def test_swebench_kind_raises_when_neither_sidecar_nor_rows_have_cases():
    with pytest.raises(ValueError, match="cannot reconstruct a SWE-bench Suite"):
        suite_from_meta({"assay_kind": SWEBENCH_ASSAY_KIND}, rows=[], cases_sidecar=[])


def test_read_cases_sidecar_returns_empty_when_absent(tmp_path):
    cells = tmp_path / "coding_cells.jsonl"
    cells.write_text("")
    assert read_cases_sidecar(cells) == []


def test_read_cases_sidecar_rejects_a_non_array(tmp_path):
    cells = tmp_path / "corrupt_cells.jsonl"
    cells.write_text("")
    (cells.with_suffix(".cases.json")).write_text(json.dumps({"not": "a list"}))
    with pytest.raises(ValueError, match="malformed"):
        read_cases_sidecar(cells)


def test_coding_dispatch_still_reads_a_coding_fixture(tmp_path):
    cfg = {
        "strong_model": "s",
        "weak_models": ["w"],
        "trials": 1,
        "margin": 0.1,
        "n_problems": 2,
    }
    row = {
        "arm": "strong_ref",
        "role": "baseline",
        "case_id": coding_problem_bank()[0].problem_id,
        "trial": 0,
        "passed": True,
        "elapsed_ms": 100,
    }

    report, meta = report_from_cells(_write_run(tmp_path / "coding_cells.jsonl", cfg, [row], []))

    assert report.suite == "coding-firewalled"
    assert meta["_provenance"] == "verified"


async def test_swebench_two_arm_report_exercises_delta_verdict_and_ci(tmp_path):
    root = await finished_run(tmp_path / "control")
    cfg = {
        "assay_kind": SWEBENCH_ASSAY_KIND,
        "arm_name": "candidate",
        "role": "full",
        "control_arm": "control",
        "margin": 0.10,
        "pass_k": 1,
    }
    case_ids = [f"case_{i:03d}" for i in range(6)]
    control = {"arm": "control", "role": "baseline", "trial": 0, "passed": False, "root": root}
    candidate = {"arm": "candidate", "role": "full", "trial": 0, "passed": True}
    rows = [{**arm, "case_id": cid} for cid in case_ids for arm in (control, candidate)]
    sidecar = [
        {"case_id": cid, "instance_id": f"repo__thing-{i}"} for i, cid in enumerate(case_ids)
    ]

    report, _meta = report_from_cells(_write_run(tmp_path / "two_arm.jsonl", cfg, rows, sidecar))

    assert report.control_arm == "control"
    by_name = {a.arm: a for a in report.arms}
    assert set(by_name) == {"control", "candidate"}

    ctrl = by_name["control"]
    assert ctrl.delta_vs_control is None
    assert ctrl.discordant_control_only is None
    assert ctrl.equivalence is None
    assert ctrl.pass_rate == 0.0

    cand = by_name["candidate"]
    assert cand.pass_rate == 1.0
    assert cand.delta_vs_control == pytest.approx(1.0)
    assert cand.discordant_control_only == 0
    assert cand.discordant_arm_only == 6
    assert cand.p_value is not None and cand.p_value < 0.05
    assert cand.ci_low is not None and cand.ci_high is not None
    assert cand.ci_low > 0.0
    assert cand.equivalence == "superior"


def test_cells_module_exposes_kind_constants():
    assert CODING_ASSAY_KIND == "coding"
    assert SWEBENCH_ASSAY_KIND == "swebench"


def test_caseresult_from_row_reads_recall_columns_when_present():
    row = {
        "arm": "solver",
        "role": "full",
        "case_id": "c0",
        "trial": 0,
        "passed": True,
        "recall_at_k": 0.5,
        "full_recall_at_k": False,
    }
    cr = caseresult_from_row(row)
    assert cr.result.recall_at_k == 0.5
    assert cr.result.full_recall_at_k is False


def test_caseresult_from_row_recall_none_on_a_row_without_the_columns():
    row = {"arm": "solver", "role": "full", "case_id": "c0", "trial": 0, "passed": True}
    cr = caseresult_from_row(row)
    assert cr.result.recall_at_k is None
    assert cr.result.full_recall_at_k is None


def test_caseresult_from_row_recall_explicit_null():
    row = {
        "arm": "solver",
        "role": "full",
        "case_id": "c0",
        "trial": 0,
        "passed": True,
        "recall_at_k": None,
        "full_recall_at_k": None,
    }
    cr = caseresult_from_row(row)
    assert cr.result.recall_at_k is None
    assert cr.result.full_recall_at_k is None
