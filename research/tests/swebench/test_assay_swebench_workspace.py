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
