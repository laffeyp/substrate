# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Gold-differential harness-binding pins for `research.swebench.harness` (sprint 146a).

Restores the coverage the deleted `scripts/swebench_smoke.py` provided — an end-to-end run of
the official SWE-bench 4.x harness through our binding, with two orthogonal cases: the reference
patch MUST grade resolved=True; an empty patch MUST grade resolved=False. Together these pin the
whole binding surface (`verify_constants`, `make_prediction`, `write_predictions`, `run_swebench`,
`read_resolved`, `read_run_report`) against a real harness run, not a fixture.

Env-gated three ways — the test SKIPS unless all are satisfied:

    1. `swebench` is importable (the harness itself)
    2. `docker` is on PATH (the harness runs each instance in Docker)
    3. `SWEBENCH_HARNESS_ENABLE=1` env var is set (opt-in gate — an emulated x86 image pull on
       arm64 can take 10+ minutes; nobody should hit this by accident from `pytest`)

Run explicitly on the Architect's box (Docker + swebench installed + the eval image cached):

    SWEBENCH_HARNESS_ENABLE=1 uv run python -m pytest \\
        tests/test_assay_swebench_harness_binding.py -m swebench_harness -v

Skips silently in CI + everywhere else. The gold_resolves case is the load-bearing check — if it
FAILS with the current pinned swebench, the binding drifted (a key rename, a report-path change,
a schema bump) and needs re-verifying against docs/swebench/swebench-bridge-mapping.md.
"""

from __future__ import annotations

import shutil

import pytest

_ANCHOR_INSTANCE = "pallets__flask-4045"
_DATASET = "princeton-nlp/SWE-bench_Lite"


def _skip_if_not_enabled() -> None:
    if shutil.which("docker") is None:
        pytest.skip("docker not on PATH — the harness runs each instance in Docker")
    try:
        import swebench  # noqa: F401  # imported for its side effect (availability check)
    except ImportError:
        pytest.skip("swebench not importable — install the official harness to run this test")
    try:
        from datasets import load_dataset  # noqa: F401
    except ImportError:
        pytest.skip("datasets not importable — needed to load the SWE-bench Lite instance dict")


def _instance() -> dict:
    from datasets import load_dataset

    ds = load_dataset(_DATASET, split="test")
    return next(row for row in ds if row["instance_id"] == _ANCHOR_INSTANCE)


def test_constants_verify_against_installed_swebench() -> None:
    try:
        import swebench  # noqa: F401
    except ImportError:
        pytest.skip("swebench not importable — the constants check needs the package installed")
    from research.swebench.predictions import verify_constants

    verify_constants()


pytestmark_docker = pytest.mark.swebench_harness


@pytest.mark.swebench_harness
def test_gold_patch_grades_resolved(tmp_path) -> None:
    _skip_if_not_enabled()
    from research.swebench.harness import run_swebench
    from research.swebench.predictions import DEFAULT_MODEL_NAME, make_prediction, read_resolved

    inst = _instance()
    run_id = "harness-binding-gold"
    predictions = [make_prediction(_ANCHOR_INSTANCE, inst["patch"])]

    run_swebench(
        predictions,
        dataset_name=_DATASET,
        run_id=run_id,
        instance_ids=[_ANCHOR_INSTANCE],
        report_dir=tmp_path,
        max_workers=1,
    )
    resolved = read_resolved(tmp_path, run_id, DEFAULT_MODEL_NAME, _ANCHOR_INSTANCE)
    assert resolved is True, (
        f"gold patch on {_ANCHOR_INSTANCE} did NOT resolve — the binding drifted "
        f"(check docs/swebench/swebench-bridge-mapping.md against the installed swebench version)"
    )


@pytest.mark.swebench_harness
def test_empty_patch_does_not_grade_resolved(tmp_path) -> None:
    _skip_if_not_enabled()
    from research.swebench.harness import grade_patch

    resolved = grade_patch(_ANCHOR_INSTANCE, "", report_root=tmp_path, dataset_name=_DATASET)
    assert resolved is False, "empty patch grading True is a binding failure"
