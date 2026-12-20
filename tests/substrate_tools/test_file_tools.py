# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the read_file, grep and glob tools: line numbers, offsets, regexes and sorted matches."""

import pytest

from tests.support.tool_loop import SUITE


def test_read_file_is_line_numbered_with_offset_limit_and_no_silent_truncation(tmp_path):
    from substrate_tools.tool_arguments import decode_arguments

    _tool = SUITE["read_file"]

    def read(args):
        return _tool.run(decode_arguments(_tool, args))

    f = tmp_path / "f.txt"
    f.write_text("".join(f"line{i}\n" for i in range(1, 6)), encoding="utf-8")
    assert read([str(f)]) == "1\tline1\n2\tline2\n3\tline3\n4\tline4\n5\tline5"
    assert read([str(f), 4]) == "4\tline4\n5\tline5"
    out = read([str(f), 1, 2])
    assert out.startswith("1\tline1\n2\tline2")
    assert "3 more line(s)" in out and "read_file(path, 3)" in out
    mid = read([str(f), 2, 2])
    assert mid.startswith("2\tline2\n3\tline3")
    assert "2 more line(s)" in mid and "read_file(path, 4)" in mid
    empty = tmp_path / "empty.txt"
    empty.write_text("", encoding="utf-8")
    assert read([str(empty)]) == "(file is empty)"
    assert read([str(f), 10]) == "(no lines at offset 10; the file has 5 line(s))"
    import pytest as _pytest

    with _pytest.raises(ValueError, match="limit must be >= 1"):
        read([str(f), 2, 0])


def test_grep_is_a_real_regex_and_invalid_pattern_is_a_typed_failure(tmp_path):
    from substrate_tools.tool_arguments import decode_arguments

    _grep = SUITE["grep"]

    def grep(args):
        return _grep.run(decode_arguments(_grep, args))

    f = tmp_path / "code.py"
    f.write_text("foo = 1\nbar = 22\nfoo_bar = 3\n", encoding="utf-8")
    hits = grep([r"= \d\d$", str(f)])
    assert len(hits) == 1 and "bar = 22" in hits[0]
    assert len(grep([r"^foo(_bar)? =", str(f)])) == 2
    with pytest.raises(ValueError, match="invalid regex"):
        grep(["(unclosed", str(f)])


def test_glob_matches_files_by_pattern_sorted(tmp_path):
    from substrate_tools.tool_arguments import decode_arguments

    _glob = SUITE["glob"]

    def glob(args):
        return _glob.run(decode_arguments(_glob, args))

    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "a.py").write_text("", encoding="utf-8")
    (tmp_path / "pkg" / "b.py").write_text("", encoding="utf-8")
    (tmp_path / "pkg" / "c.txt").write_text("", encoding="utf-8")
    hits = glob(["**/*.py", str(tmp_path)])
    assert [h.rsplit("/", 1)[-1] for h in hits] == ["a.py", "b.py"]
    assert hits == sorted(hits)
