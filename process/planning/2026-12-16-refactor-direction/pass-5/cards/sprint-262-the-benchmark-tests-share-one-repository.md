---
id: 262
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 262 — the benchmark's tests share one repository and one reader of events

## scope

`research/tests/conftest.py` gains two fixtures: `git_repository`, which commits the files a test names, and `boundary_events`, which reads the events one boundary wrote to stderr. The tests of a patch are the first to use the repository, and they call public functions only.

## prerequisites

- none

## context_files

- `../standards/python-form.md`, rules 12 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/tests/conftest.py`
- `research/tests/swebench/test_assay_swebench_workspace.py`
- `research/swebench/workspace.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The Docker tier stays opt-in, by `SWEBENCH_HARNESS_ENABLE=1`.
- Every header that the old tests gave to `_section_b_path` is given to `filter_diff`, but for a line that is no header, which `filter_diff` never asks about.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/conftest.py`
- `research/tests/swebench/test_assay_swebench_workspace.py`

### Edits

1. **`research/tests/conftest.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Fixtures and collection rules for the research tests."""

from __future__ import annotations

import json
import os
import subprocess
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

import pytest


@pytest.fixture
def research_root() -> Path:
    return Path(__file__).resolve().parent.parent


@pytest.fixture
def git_repository(tmp_path: Path) -> Callable[[Mapping[str, bytes]], Path]:
    def commit(files: Mapping[str, bytes]) -> Path:
        root = tmp_path / "repository"
        for name, content in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        for command in (
            ["init", "-q"],
            ["add", "-A"],
            ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "base"],
        ):
            subprocess.run(["git", "-C", str(root), *command], capture_output=True, check=True)
        return root

    return commit


@pytest.fixture
def boundary_events(
    capsys: pytest.CaptureFixture[str],
) -> Callable[[str], list[dict[str, Any]]]:
    def read(boundary: str) -> list[dict[str, Any]]:
        lines = capsys.readouterr().err.splitlines()
        events = [json.loads(line) for line in lines if line.startswith("{")]
        return [event for event in events if event["boundary"] == boundary]

    return read


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    if os.environ.get("SWEBENCH_HARNESS_ENABLE") == "1":
        return
    skip = pytest.mark.skip(
        reason="SWEBENCH_HARNESS_ENABLE=1 not set — the Docker tier is opt-in "
        "(a swebench Docker run can take 10+ minutes under emulation)"
    )
    for item in items:
        if item.get_closest_marker("swebench_harness"):
            item.add_marker(skip)
```

2. **`research/tests/swebench/test_assay_swebench_workspace.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a changed checkout becomes a patch with its test-file edits dropped."""

import pytest

from research.swebench.workspace import (
    filter_diff,
    graded_test_files,
    is_test_file,
    workspace_diff,
)

_DIFF = """diff --git a/src/app.py b/src/app.py
index 111..222 100644
--- a/src/app.py
+++ b/src/app.py
@@ -1 +1 @@
-x = 1
+x = 2
diff --git a/tests/test_app.py b/tests/test_app.py
index 333..444 100644
--- a/tests/test_app.py
+++ b/tests/test_app.py
@@ -1 +1 @@
-assert x == 1
+assert x == 2
"""

_FILES = {"app.py": b"def f():\n    return 1\n", "tests/test_app.py": b"assert f() == 1\n"}


@pytest.mark.parametrize(
    "path",
    [
        "tests/test_basic.py",
        "pkg/foo_test.py",
        "conftest.py",
        "tests/conftest.py",
        "django/contrib/admin/tests.py",
    ],
)
def test_a_file_of_tests_is_known_by_its_name(path):
    assert is_test_file(path)


@pytest.mark.parametrize("path", ["src/flask/blueprints.py", "setup.py", "django/test/client.py"])
def test_a_file_of_source_is_no_test_file(path):
    assert not is_test_file(path)


def test_graded_test_files_parses_the_graded_test_set():
    test_patch = (
        "diff --git a/tests/test_x.py b/tests/test_x.py\n"
        "--- a/tests/test_x.py\n+++ b/tests/test_x.py\n"
        "diff --git a/app/tests.py b/app/tests.py\n--- /dev/null\n+++ b/app/tests.py\n"
    )

    assert graded_test_files(test_patch) == {"tests/test_x.py", "app/tests.py"}


def test_filter_diff_drops_drop_files_even_when_not_test_named():
    diff = (
        "diff --git a/app/weird_grader.py b/app/weird_grader.py\n@@ -1 +1 @@\n-a\n+b\n"
        "diff --git a/src/app.py b/src/app.py\n@@ -1 +1 @@\n-x\n+y\n"
    )

    kept = filter_diff(diff, drop_files=frozenset({"app/weird_grader.py"}))

    assert "src/app.py" in kept and "weird_grader.py" not in kept


def test_filter_diff_drops_test_sections_keeps_source():
    kept = filter_diff(_DIFF)

    assert "a/src/app.py" in kept and "+x = 2" in kept
    assert "tests/test_app.py" not in kept and "assert x == 2" not in kept


def test_filter_diff_handles_quoted_test_path():
    diff = (
        'diff --git "a/tests/test_weird thing.py" "b/tests/test_weird thing.py"\n'
        "@@ -1 +1 @@\n-a\n+b\n"
        "diff --git a/src/app.py b/src/app.py\n@@ -1 +1 @@\n-x\n+y\n"
    )

    kept = filter_diff(diff)

    assert "src/app.py" in kept and "+y" in kept
    assert "test_weird thing.py" not in kept


@pytest.mark.parametrize("header", ["diff --git mangled-header-no-paths", "diff --git broken"])
def test_filter_diff_drops_a_section_whose_header_names_no_file(header):
    diff = (
        "diff --git a/src/keep.py b/src/keep.py\n@@ -1 +1 @@\n-x\n+y\n"
        f"{header}\n@@ -1 +1 @@\n-secret\n+leak\n"
    )

    kept = filter_diff(diff)

    assert "src/keep.py" in kept and "+y" in kept
    assert "+leak" not in kept


@pytest.mark.parametrize(
    ("header", "path"),
    [
        ("diff --git a/src/foo.py b/src/foo.py", "src/foo.py"),
        ('diff --git "a/path with space.py" "b/path with space.py"', "path with space.py"),
        ('diff --git a/old_name.py "b/new name.py"', "new name.py"),
        ('diff --git "a/old name.py" b/new_name.py', "new_name.py"),
    ],
)
def test_a_section_is_known_by_the_new_name_in_its_header(header, path):
    section = f"{header}\n@@ -1 +1 @@\n-x\n+y\n"

    assert filter_diff(section) == section
    assert filter_diff(section, drop_files=frozenset({path})) == ""


def test_workspace_diff_on_a_real_repo_drops_test_edits(git_repository):
    repository = git_repository(_FILES)
    (repository / "app.py").write_text("def f():\n    return 2\n")
    (repository / "tests" / "test_app.py").write_text("assert f() == 2\n")

    patch = workspace_diff(str(repository))

    assert "app.py" in patch and "+    return 2" in patch
    assert "test_app.py" not in patch


def test_workspace_diff_empty_when_nothing_changed(git_repository):
    assert workspace_diff(str(git_repository(_FILES))) == ""


def test_workspace_diff_captures_a_new_file(git_repository):
    repository = git_repository(_FILES)
    (repository / "newmod.py").write_text("y = 9\n")

    patch = workspace_diff(str(repository))

    assert "newmod.py" in patch and "+y = 9" in patch
```

### Content assertions

- `sh -c '! grep -n "_section_b_path" research/tests/swebench/test_assay_swebench_workspace.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/conftest.py research/tests/swebench/test_assay_swebench_workspace.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/conftest.py research/tests/swebench/test_assay_swebench_workspace.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/tests/conftest.py research/tests/swebench/test_assay_swebench_workspace.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: seven test files each build a git repository, and three each read events from stderr. The later cards take both from here.
- 21: the header is tested by what `filter_diff` keeps and drops, where four tests called a private function.

## done criteria

The tests of a patch pass, and `git_repository` is the one place that commits a fixture for them.

## notes

Fixtures that several test modules share stand in `conftest.py` (pytest, "conftest.py: sharing fixtures across multiple files"). No test goes: the four of `_section_b_path` are the cases of `test_a_section_is_known_by_the_new_name_in_its_header` and `test_filter_diff_drops_a_section_whose_header_names_no_file`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
