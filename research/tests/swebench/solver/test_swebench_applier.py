# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Observation contract for the SEARCH/REPLACE applier (sprint 135, gate #2).

The applier is DETERMINISTic given (candidate text, repo state), so its observation contract is an
ordinary unit test (design §4b / KIT_DIARY 11). Real git repos in tmp; asserts on the structured
result
+ the produced model_patch + the on-disk bytes. Every tier and every reject path is exercised.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from research.swebench.solver.applier import apply_candidate, parse_candidate


def _repo(tmp_path: Path, files: dict[str, bytes]) -> str:
    d = str(tmp_path / "repo")
    Path(d).mkdir()
    for rel, data in files.items():
        p = Path(d) / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    for args in (
        ["git", "-C", d, "init", "-q"],
        ["git", "-C", d, "config", "user.email", "t@t"],
        ["git", "-C", d, "config", "user.name", "t"],
        ["git", "-C", d, "add", "-A"],
        ["git", "-C", d, "commit", "-qm", "base"],
    ):
        subprocess.run(args, capture_output=True, check=True)
    return d


def _block(path: str, search: str, replace: str) -> str:
    return f"# path: {path}\n<<<<<<< SEARCH\n{search}\n=======\n{replace}\n>>>>>>> REPLACE\n"


def test_exact_match_applies_and_diffs(tmp_path):
    d = _repo(tmp_path, {"m.py": b"def f(x):\n    return x\n"})
    r = apply_candidate(_block("m.py", "    return x", "    return x + 1"), d)
    assert r.applied and not r.creates_file
    assert "+    return x + 1" in r.model_patch and "-    return x" in r.model_patch
    assert (Path(d) / "m.py").read_text() == "def f(x):\n    return x + 1\n"


def test_whitespace_flexible_match_tier2(tmp_path):
    d = _repo(tmp_path, {"m.py": b"class C:\n    def f(self):\n        return 1\n"})
    search = "def f(self):\n    return 1"
    replace = "def f(self):\n    return 2"
    assert search not in "class C:\n    def f(self):\n        return 1\n"
    r = apply_candidate(_block("m.py", search, replace), d)
    assert r.applied, r.error
    assert (Path(d) / "m.py").read_text() == "class C:\n    def f(self):\n        return 2\n"


def test_not_found_rejects(tmp_path):
    d = _repo(tmp_path, {"m.py": b"a = 1\n"})
    r = apply_candidate(_block("m.py", "b = 2", "b = 3"), d)
    assert not r.applied and r.error is not None and "not found" in r.error
    assert (Path(d) / "m.py").read_text() == "a = 1\n"


def test_ambiguous_rejects(tmp_path):
    d = _repo(tmp_path, {"m.py": b"x = 0\nx = 0\n"})
    r = apply_candidate(_block("m.py", "x = 0", "x = 9"), d)
    assert not r.applied and r.error is not None and "ambiguous" in r.error


def test_overlapping_blocks_reject(tmp_path):
    d = _repo(tmp_path, {"m.py": b"a = 1\nb = 2\nc = 3\n"})
    text = _block("m.py", "a = 1\nb = 2", "X = 1\nY = 2") + _block(
        "m.py", "b = 2\nc = 3", "Y = 2\nZ = 3"
    )
    r = apply_candidate(text, d)
    assert not r.applied and r.error is not None and "overlap" in r.error
    assert (Path(d) / "m.py").read_text() == "a = 1\nb = 2\nc = 3\n"


def test_within_line_match_rejects(tmp_path):
    d = _repo(tmp_path, {"m.py": b"y = 1234\n"})
    r = apply_candidate(_block("m.py", "y = 1", "y = 5"), d)
    assert not r.applied and r.error is not None and "not found" in r.error
    assert (Path(d) / "m.py").read_text() == "y = 1234\n"


def test_path_traversal_rejects(tmp_path):
    d = _repo(tmp_path, {"m.py": b"x = 1\n"})
    r = apply_candidate(_block("../escaped.py", "", "PWNED = 1\n"), d)
    assert not r.applied and r.error is not None and "escapes" in r.error
    assert not (Path(d).parent / "escaped.py").exists()


def test_absolute_path_rejects(tmp_path):
    d = _repo(tmp_path, {"m.py": b"x = 1\n"})
    r = apply_candidate(_block("/tmp/swebench_escape.py", "", "X = 1\n"), d)
    assert not r.applied and r.error is not None and "escapes" in r.error


def test_noop_empty_diff_rejects(tmp_path):
    d = _repo(tmp_path, {"m.py": b"k = 1\n"})
    r = apply_candidate(_block("m.py", "k = 1", "k = 1"), d)
    assert not r.applied and r.error is not None and "no-op" in r.error


def test_eof_no_trailing_newline(tmp_path):
    d = _repo(tmp_path, {"m.py": b"a = 1\nb = 2"})
    r = apply_candidate(_block("m.py", "b = 2", "b = 3"), d)
    assert r.applied, r.error
    assert (Path(d) / "m.py").read_bytes() == b"a = 1\nb = 3"


def test_tab_space_tier2_limitation_documented(tmp_path):
    d = _repo(tmp_path, {"m.py": b"def f():\n\treturn 1\n"})
    r = apply_candidate(_block("m.py", "def f():\n    return 1", "def f():\n    return 2"), d)
    assert r.applied
    assert "    return 2" in (Path(d) / "m.py").read_text()


def test_file_creation_empty_search(tmp_path):
    d = _repo(tmp_path, {"m.py": b"x = 1\n"})
    r = apply_candidate(_block("new_mod.py", "", "VALUE = 42\n"), d)
    assert r.applied and r.creates_file
    assert "new file mode" in r.model_patch and "+VALUE = 42" in r.model_patch
    assert (Path(d) / "new_mod.py").read_text() == "VALUE = 42\n"


def test_empty_search_on_existing_file_rejects(tmp_path):
    d = _repo(tmp_path, {"m.py": b"x = 1\n"})
    r = apply_candidate(_block("m.py", "", "OVERWRITE\n"), d)
    assert not r.applied and r.error is not None and "existing" in r.error


def test_crlf_preserved(tmp_path):
    d = _repo(tmp_path, {"w.py": b"line1\r\nline2\r\n"})
    r = apply_candidate(_block("w.py", "line2", "line2x"), d)
    assert r.applied, r.error
    assert (Path(d) / "w.py").read_bytes() == b"line1\r\nline2x\r\n"


def test_atomic_across_files(tmp_path):
    d = _repo(tmp_path, {"a.py": b"aaa\n", "b.py": b"bbb\n"})
    text = _block("a.py", "aaa", "AAA") + _block("b.py", "zzz", "ZZZ")
    r = apply_candidate(text, d)
    assert not r.applied and r.error is not None
    assert (Path(d) / "a.py").read_text() == "aaa\n"
    assert (Path(d) / "b.py").read_text() == "bbb\n"


def test_multiple_disjoint_blocks_one_file(tmp_path):
    d = _repo(tmp_path, {"m.py": b"top = 1\nmid = 2\nbot = 3\n"})
    text = _block("m.py", "top = 1", "top = 11") + _block("m.py", "bot = 3", "bot = 33")
    r = apply_candidate(text, d)
    assert r.applied, r.error
    assert (Path(d) / "m.py").read_text() == "top = 11\nmid = 2\nbot = 33\n"


def test_parse_rejects_unterminated_block():
    import pytest

    with pytest.raises(ValueError):
        parse_candidate("# path: m.py\n<<<<<<< SEARCH\nfoo\n=======\nbar\n")
