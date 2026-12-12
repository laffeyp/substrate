# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The constructor every bank problem is written with, and the sandbox gate they share."""

from research.assay.coding import CodingProblem

# `-c /dev/null` makes pytest ignore any config FILE in the sandbox (belt-and-suspenders with the
# gate's sanitize_candidate_artifacts): a candidate cannot slip an `addopts = "--co"` past the
# grade.
_GATE = "ruff check . && mypy --strict . && python -m pytest -c /dev/null -q"


def make_problem(
    pid: str, module: str, signature: str, desc: str, dev: str, grade: str
) -> CodingProblem:
    spec = (
        f"Write `{signature}` in {module}.py: {desc} Output ONLY a `# path: {module}.py` line then a "
        f"fenced ```python block. Fully type-annotated; add no unused import; must pass mypy --strict."
    )
    return CodingProblem(
        problem_id=pid,
        spec=spec,
        dev_gate=_GATE,
        dev_fixtures={"test_dev.py": dev},
        grading_command=_GATE,
        grading_tests={"test_grade.py": grade},
    )
