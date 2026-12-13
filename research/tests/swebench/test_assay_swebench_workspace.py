# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The SWE-bench workspace diff seam: turn a changed checkout into a model_patch, dropping test-file
edits (which collide with the held-out test_patch and cause false not-resolves). git is real; no
Docker."""

import subprocess
from pathlib import Path

from research.swebench.workspace import (
    filter_diff,
    graded_test_files,
    is_test_file,
    workspace_diff,
)


def test_is_test_file():
    assert is_test_file("tests/test_basic.py")
    assert is_test_file("pkg/foo_test.py")
    assert is_test_file("conftest.py") and is_test_file("tests/conftest.py")
    assert is_test_file("django/contrib/admin/tests.py")
    assert not is_test_file("src/flask/blueprints.py")
    assert not is_test_file("setup.py")
    assert not is_test_file("django/test/client.py")


def test_graded_test_files_parses_the_graded_test_set():
    tp = (
        "diff --git a/tests/test_x.py b/tests/test_x.py\n--- a/tests/test_x.py\n+++ b/tests/test_x.py\n"
        "diff --git a/app/tests.py b/app/tests.py\n--- /dev/null\n+++ b/app/tests.py\n"
    )
    assert graded_test_files(tp) == {"tests/test_x.py", "app/tests.py"}


def test_filter_diff_drops_drop_files_even_when_not_test_named():
    diff = (
        "diff --git a/app/weird_grader.py b/app/weird_grader.py\n@@ -1 +1 @@\n-a\n+b\n"
        "diff --git a/src/app.py b/src/app.py\n@@ -1 +1 @@\n-x\n+y\n"
    )
    out = filter_diff(diff, drop_files=frozenset({"app/weird_grader.py"}))
    assert "src/app.py" in out and "weird_grader.py" not in out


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


def test_filter_diff_drops_test_sections_keeps_source():
    out = filter_diff(_DIFF)
    assert "a/src/app.py" in out and "+x = 2" in out
    assert "tests/test_app.py" not in out and "assert x == 2" not in out


def test_filter_diff_handles_quoted_test_path():
    diff = (
        'diff --git "a/tests/test_weird thing.py" "b/tests/test_weird thing.py"\n@@ -1 +1 @@\n-a\n+b\n'
        "diff --git a/src/app.py b/src/app.py\n@@ -1 +1 @@\n-x\n+y\n"
    )
    out = filter_diff(diff)
    assert "src/app.py" in out and "+y" in out
    assert "test_weird thing.py" not in out


def test_filter_diff_drops_unparseable_header_fail_safe():
    diff = (
        "diff --git a/src/keep.py b/src/keep.py\n@@ -1 +1 @@\n-x\n+y\n"
        "diff --git mangled-header-no-paths\n@@ -1 +1 @@\n-secret\n+leak\n"
    )
    out = filter_diff(diff)
    assert "src/keep.py" in out and "+y" in out
    assert "+leak" not in out


def _git_repo(tmp_path) -> Path:
    d = tmp_path / "repo"
    d.mkdir()
    (d / "app.py").write_text("def f():\n    return 1\n")
    (d / "tests").mkdir()
    (d / "tests" / "test_app.py").write_text("assert f() == 1\n")
    for args in (
        ["init", "-q"],
        ["config", "user.email", "t@t"],
        ["config", "user.name", "t"],
        ["add", "-A"],
        ["commit", "-qm", "base"],
    ):
        subprocess.run(["git", "-C", str(d), *args], check=True, capture_output=True)
    return d


def test_workspace_diff_on_a_real_repo_drops_test_edits(tmp_path):
    repo = _git_repo(tmp_path)
    (repo / "app.py").write_text("def f():\n    return 2\n")
    (repo / "tests" / "test_app.py").write_text("assert f() == 2\n")
    patch = workspace_diff(str(repo))
    assert "app.py" in patch and "+    return 2" in patch
    assert "test_app.py" not in patch


def test_workspace_diff_empty_when_nothing_changed(tmp_path):
    repo = _git_repo(tmp_path)
    assert workspace_diff(str(repo)) == ""


def test_workspace_diff_captures_a_new_file(tmp_path):
    repo = _git_repo(tmp_path)
    (repo / "newmod.py").write_text("y = 9\n")
    patch = workspace_diff(str(repo))
    assert "newmod.py" in patch and "+y = 9" in patch


def test_section_b_path_parses_bare_header():
    from research.swebench.workspace import _section_b_path

    assert _section_b_path("diff --git a/src/foo.py b/src/foo.py") == "src/foo.py"


def test_section_b_path_parses_both_sides_quoted_header():
    from research.swebench.workspace import _section_b_path

    assert (
        _section_b_path('diff --git "a/path with space.py" "b/path with space.py"')
        == "path with space.py"
    )


def test_section_b_path_parses_mixed_quote_headers_post_F8():
    from research.swebench.workspace import _section_b_path

    assert _section_b_path('diff --git a/old_name.py "b/new name.py"') == "new name.py"
    assert _section_b_path('diff --git "a/old name.py" b/new_name.py') == "new_name.py"


def test_section_b_path_returns_none_on_unparseable_header():
    from research.swebench.workspace import _section_b_path

    assert _section_b_path("not a diff header at all") is None
    assert _section_b_path("diff --git broken") is None
