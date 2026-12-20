# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the read_file, grep and glob tools: line numbers, offsets, regexes and sorted matches."""

import pytest

from substrate_tools.file_tools import Glob, Grep, ReadFile, glob, grep, read_file


@pytest.fixture
def five_lines(tmp_path):
    file = tmp_path / "f.txt"
    file.write_text("".join(f"line{i}\n" for i in range(1, 6)), encoding="utf-8")
    return file


def test_each_line_is_read_with_its_number(tmp_path, five_lines):
    text = read_file(tmp_path, ReadFile("f.txt"))

    assert text == "1\tline1\n2\tline2\n3\tline3\n4\tline4\n5\tline5"


def test_a_read_begins_at_its_offset(tmp_path, five_lines):
    assert read_file(tmp_path, ReadFile("f.txt", offset=4)) == "4\tline4\n5\tline5"


@pytest.mark.parametrize(
    ("offset", "text"),
    [
        (1, "1\tline1\n2\tline2\n… 3 more line(s); read_file(path, 3) for the rest"),
        (2, "2\tline2\n3\tline3\n… 2 more line(s); read_file(path, 4) for the rest"),
    ],
)
def test_a_read_that_stops_early_says_where_to_go_on(tmp_path, five_lines, offset, text):
    assert read_file(tmp_path, ReadFile("f.txt", offset=offset, limit=2)) == text


def test_an_empty_file_is_said_to_be_empty(tmp_path):
    (tmp_path / "empty.txt").write_text("", encoding="utf-8")

    assert read_file(tmp_path, ReadFile("empty.txt")) == "(file is empty)"


def test_a_read_past_the_end_says_how_long_the_file_is(tmp_path, five_lines):
    text = read_file(tmp_path, ReadFile("f.txt", offset=10))

    assert text == "(no lines at offset 10; the file has 5 line(s))"


def test_a_read_of_no_lines_is_refused(tmp_path, five_lines):
    with pytest.raises(ValueError, match="limit must be >= 1"):
        read_file(tmp_path, ReadFile("f.txt", offset=2, limit=0))


def test_a_very_long_line_is_cut_and_says_how_long_it_is(tmp_path):
    (tmp_path / "wide.txt").write_text("x" * 2001, encoding="utf-8")

    text = read_file(tmp_path, ReadFile("wide.txt"))

    assert text == f"1\t{'x' * 2000}… [line 2001 chars; first 2000 shown]"


@pytest.mark.parametrize(
    ("regex", "lines"),
    [(r"= \d\d$", ["2: bar = 22"]), (r"^foo(_bar)? =", ["1: foo = 1", "3: foo_bar = 3"])],
)
def test_a_grep_reads_its_pattern_as_a_regex(tmp_path, regex, lines):
    file = tmp_path / "code.py"
    file.write_text("foo = 1\nbar = 22\nfoo_bar = 3\n", encoding="utf-8")

    assert grep(tmp_path, Grep(regex)) == [f"{file}:{line}" for line in lines]


def test_a_broken_regex_is_refused(tmp_path):
    with pytest.raises(ValueError, match="invalid regex"):
        grep(tmp_path, Grep("(unclosed"))


def test_a_glob_gives_the_matching_files_sorted(tmp_path):
    (tmp_path / "pkg").mkdir()
    for name in ("b.py", "a.py", "c.txt"):
        (tmp_path / "pkg" / name).write_text("", encoding="utf-8")

    hits = glob(tmp_path, Glob("**/*.py"))

    assert hits == [str(tmp_path / "pkg" / "a.py"), str(tmp_path / "pkg" / "b.py")]
