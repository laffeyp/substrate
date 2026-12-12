# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

import pytest

from tests.support.tool_loop import SUITE


# ── canonical-semantics unit tests for the hardened read-only tools ───────────────────────────────
# These call the tool `run` functions directly: they're deterministic given a filesystem, so a unit
# test is the precise, cheap check (the loop integration is covered above). Behaviors match the
# canonical agent_toolset_20260401 contracts (line-numbered read, real-regex grep, glob).


def test_read_file_is_line_numbered_with_offset_limit_and_no_silent_truncation(tmp_path):
    from substrate.agents.tools.tool_arguments import decode_arguments

    _tool = SUITE["read_file"]

    def read(args):
        return _tool.run(decode_arguments(_tool, args))

    f = tmp_path / "f.txt"
    f.write_text("".join(f"line{i}\n" for i in range(1, 6)), encoding="utf-8")  # 5 lines
    # full read: canonical "<n>\t<line>", 1-based, reaches EOF -> no marker.
    assert read([str(f)]) == "1\tline1\n2\tline2\n3\tline3\n4\tline4\n5\tline5"
    # offset windows from line 4 to EOF, numbered from the offset, and — since it reaches EOF —
    # carries NO trailing marker.
    assert read([str(f), 4]) == "4\tline4\n5\tline5"
    # a window that stops SHORT of EOF does NOT cut silently — it says how many remain and how to
    # page.
    out = read([str(f), 1, 2])
    assert out.startswith("1\tline1\n2\tline2")
    assert "3 more line(s)" in out and "read_file(path, 3)" in out
    # even a mid-file window that stops short reports the remainder from its own end (lines 4-5
    # left).
    mid = read([str(f), 2, 2])
    assert mid.startswith("2\tline2\n3\tline3")
    assert "2 more line(s)" in mid and "read_file(path, 4)" in mid
    # an EMPTY file returns an explicit marker, not "" — a bare empty string reads as a failed read
    # to the model (it retries or gives up). (Hardening lifted from Claude Code's leaked read tool.)
    empty = tmp_path / "empty.txt"
    empty.write_text("", encoding="utf-8")
    assert read([str(empty)]) == "(file is empty)"
    # reproduce-then-kill (adversarial review, 2026-07-01): an out-of-range offset (past EOF)
    # yielded a bare "" — the SAME ambiguity the empty-file marker kills — and limit<=0 pointed a
    # pagination marker back to the same offset (a re-page loop). An empty window now says what
    # happened.
    assert read([str(f), 10]) == "(no lines at offset 10; the file has 5 line(s))"  # past EOF
    # limit<=0 is now a typed error naming `limit` (UI sprint 097): the old message blamed the
    # offset ("no lines at offset 2") for what was a bad limit.
    import pytest as _pytest

    with _pytest.raises(ValueError, match="limit must be >= 1"):
        read([str(f), 2, 0])


def test_grep_is_a_real_regex_and_invalid_pattern_is_a_typed_failure(tmp_path):
    from substrate.agents.tools.tool_arguments import decode_arguments

    _grep = SUITE["grep"]

    def grep(args):
        return _grep.run(decode_arguments(_grep, args))

    f = tmp_path / "code.py"
    f.write_text("foo = 1\nbar = 22\nfoo_bar = 3\n", encoding="utf-8")
    # a regex (anchored digits) — a substring test could not express this.
    hits = grep([r"= \d\d$", str(f)])
    assert len(hits) == 1 and "bar = 22" in hits[0]
    # alternation, also regex-only.
    assert len(grep([r"^foo(_bar)? =", str(f)])) == 2
    # an invalid regex is a typed failure the model can read, not a crash.
    with pytest.raises(ValueError, match="invalid regex"):
        grep(["(unclosed", str(f)])


def test_glob_matches_files_by_pattern_sorted(tmp_path):
    from substrate.agents.tools.tool_arguments import decode_arguments

    _glob = SUITE["glob"]

    def glob(args):
        return _glob.run(decode_arguments(_glob, args))

    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "a.py").write_text("", encoding="utf-8")
    (tmp_path / "pkg" / "b.py").write_text("", encoding="utf-8")
    (tmp_path / "pkg" / "c.txt").write_text("", encoding="utf-8")
    hits = glob(["**/*.py", str(tmp_path)])
    assert [h.rsplit("/", 1)[-1] for h in hits] == ["a.py", "b.py"]  # sorted, .txt excluded
    assert hits == sorted(hits)  # stable order for a replayable list
