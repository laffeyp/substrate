---
id: 1002
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1002 — two long tests of the workspace routes ask one thing each

*Committed in substrate-ui.*

## scope

The test of the search by name has 78 lines, 63 of them the same record of the trace written seven times. The test of the prepared replace has 93 lines and asks seven requests of four kinds. The first gets a function for the repeated record; the second becomes four tests.

## prerequisites

- 627, 630, 632 (change what they check)
- 944 (the place of the files)
- 961, 965, 971, 972 (change the tests)

## context_files

- `../standards/python-form.md`, rules 12, 14 and 21
- `../sdd-kit-3/AGENTS.md`
- `tests/backend/workspace/test_file_routes_listing.py`, `tests/backend/workspace/test_file_routes_search.py`
- `tests/support/file_routes.py`, `tests/fixtures/workspace_builder.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Both tests keep their names. Three are added, and every request, answer and record of the trace of today stands in one of them.

## artifact contract

### Files created

- none

### Files modified

- the two tests under `context_files`

### Edits

1. **`tests/backend/workspace/test_file_routes_listing.py`**. Directly below its imports, new:

```python
NOTHING_FOUND = {"files": [], "folders": [], "truncated": False, "unreadable": 0}
```

The test `test_files_find_matches_names_of_files_and_folders`, whole. New:

```python
def _find_record(name_length: int, **changed: object) -> dict[str, object]:
    return {
        "fuzzy": False,
        "name_length": name_length,
        "files": 0,
        "folders": 0,
        "truncated": False,
        "unreadable": 0,
        **changed,
    }


def test_files_find_matches_names_of_files_and_folders(daemon: Daemon) -> None:
    mark = trace_mark()
    for query, found in (
        ("?q=util", {"files": ["src/deep/nested/util.py"]}),
        ("?q=DEEP", {"folders": ["src/deep"]}),
        ("?q=ap&fuzzy=1", {"files": ["src/app.py"]}),
        (
            "?q=n",
            {
                "files": [".gitignore", "big_lines.txt", "data/pic.bin", "latin.txt"],
                "folders": ["src/deep/nested"],
            },
        ),
        ("?q=needle", {}),
        ("?q=debug", {}),
        ("", {}),
    ):
        assert daemon.get("files/find" + query) == (200, {**NOTHING_FOUND, **found}), query
    recorded = [payload for _, payload in traced_events(mark, daemon.sid, Signal.FILES_FOUND)]
    assert recorded == [
        _find_record(4, files=1),
        _find_record(4, folders=1),
        _find_record(2, files=1, fuzzy=True),
        _find_record(1, files=4, folders=1),
        _find_record(6),
        _find_record(5),
        _find_record(0),
    ]
```

2. **`tests/backend/workspace/test_file_routes_search.py`**. Below `NO_MATCH`, new:

```python
README, UTIL = COMMITTED["README.md"], COMMITTED["src/deep/nested/util.py"]
IN_README = {
    "path": "README.md",
    "text": "# Fixture\nfind the HAY here\n",
    "before": README.decode(),
    "sha256": sha256_hex(README),
    "replaced": 1,
    "buffer": False,
}
IN_UTIL = {
    "path": "src/deep/nested/util.py",
    "text": "HAY = 1\nHAYs = 2\nOTHER = 3\n",
    "before": UTIL.decode(),
    "sha256": sha256_hex(UTIL),
    "replaced": 2,
    "buffer": False,
}
```

The test `test_search_replace_returns_the_new_text_of_each_file_and_writes_nothing`, whole. New:

```python
def _prepared(daemon: Daemon, mark: int) -> list[tuple[str, int, int]]:
    events = traced_events(mark, daemon.sid, Signal.FILES_REPLACE_PREPARED)
    assert all(set(payload) == {"scope", "files", "replaced"} for _, payload in events)
    return [(payload["scope"], payload["files"], payload["replaced"]) for _, payload in events]


def test_search_replace_returns_the_new_text_of_each_file_and_writes_nothing(
    daemon: Daemon,
) -> None:
    mark = trace_mark()
    before = workspace_files(daemon.ws)
    everywhere = {"q": "needle", "replace": "HAY"}
    in_one_file = {**everywhere, "path": "README.md"}
    one_match = {**everywhere, "path": "src/deep/nested/util.py", "line": 2, "index": 0}
    second_line = {**IN_UTIL, "text": "NEEDLE = 1\nHAYs = 2\nOTHER = 3\n", "replaced": 1}
    for request, files, replaced in (
        (everywhere, [IN_README, IN_UTIL], 3),
        (in_one_file, [IN_README], 1),
        (one_match, [second_line], 1),
    ):
        answer = daemon.post("search/replace", request)
        assert answer == (200, {"files": files, "replaced": replaced}), request
    assert workspace_files(daemon.ws) == before
    assert _prepared(daemon, mark) == [
        (FilesReplacePreparedScope.ALL, 2, 3),
        (FilesReplacePreparedScope.FILE, 1, 1),
        (FilesReplacePreparedScope.ONE, 1, 1),
    ]


def test_search_replace_puts_a_group_of_the_pattern_in_the_new_text(daemon: Daemon) -> None:
    mark = trace_mark()
    before = workspace_files(daemon.ws)
    status, answer = daemon.post(
        "search/replace", {"q": "ne(e)dle", "regex": True, "case": True, "replace": "[$1]"}
    )
    assert status == 200
    assert [(file["path"], file["text"], file["replaced"]) for file in answer["files"]] == [
        ("README.md", "# Fixture\nfind the [e] here\n", 1),
        ("src/deep/nested/util.py", "NEEDLE = 1\n[e]s = 2\nOTHER = 3\n", 1),
    ]
    assert workspace_files(daemon.ws) == before
    assert _prepared(daemon, mark) == [(FilesReplacePreparedScope.ALL, 2, 2)]


def test_search_replace_works_from_the_buffer_it_is_sent(daemon: Daemon) -> None:
    mark = trace_mark()
    before = workspace_files(daemon.ws)
    buffers = {"src/deep/nested/util.py": "OTHER = 9\n"}
    answer = daemon.post("search/replace", {"q": "OTHER", "replace": "X", "buffers": buffers})
    from_the_buffer = {
        **IN_UTIL,
        "text": "X = 9\n",
        "before": "OTHER = 9\n",
        "replaced": 1,
        "buffer": True,
    }
    assert answer == (200, {"files": [from_the_buffer], "replaced": 1})
    assert workspace_files(daemon.ws) == before
    assert _prepared(daemon, mark) == [(FilesReplacePreparedScope.ALL, 1, 1)]


def test_search_replace_of_nothing_is_an_empty_answer(daemon: Daemon) -> None:
    mark = trace_mark()
    before = workspace_files(daemon.ws)
    for request in ({"q": "x", "replace": "y", "path": "nope.txt"}, None):
        answer = daemon.post("search/replace", request)
        assert answer == (200, {"files": [], "replaced": 0}), request
    assert workspace_files(daemon.ws) == before
    assert _prepared(daemon, mark) == [
        (FilesReplacePreparedScope.FILE, 0, 0),
        (FilesReplacePreparedScope.ALL, 0, 0),
    ]
```

3. The format:

```
uv run --project . ruff format tests/backend/workspace/test_file_routes_listing.py tests/backend/workspace/test_file_routes_search.py
```

### Content assertions

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,F401,F811,F821 tests/backend/workspace/test_file_routes_listing.py tests/backend/workspace/test_file_routes_search.py` returns 0
- `test "$(git diff HEAD --name-only | wc -l)" -eq 2`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/backend/workspace/test_file_routes_listing.py tests/backend/workspace/test_file_routes_search.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior of the app. The tests ask a served app.

## rules

- 12: the record of a search by name is written once, with what differs given.
- 14 and 21: one kind of request for a test.

## done criteria

No test in either file has 60 lines.

## notes

`_prepared` asks for the same three keys of each record as the comparison of whole records did.

A search by name that finds nothing has three cases: a word that stands in a text and in no name, a name that an ignore file hides, and no word.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Long tests cut into their parts: one concept.
