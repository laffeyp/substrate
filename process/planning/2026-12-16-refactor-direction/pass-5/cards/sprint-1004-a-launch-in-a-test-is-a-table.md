---
id: 1004
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1004 — a launch in a test is a table

*Committed in substrate-ui.*

## scope

The fixture `home` of `test_read_trace.py` has 107 lines, and eleven records in them. The records become a table of one row each, and the fixture writes the table.

## prerequisites

- 855 (changes the test)
- 949 (its place)
- 961, 971, 972 (change the test again)

## context_files

- `../standards/python-form.md`, rules 14 and 18
- `../sdd-kit-3/AGENTS.md`
- `tests/scripts/test_read_trace.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The three files of the launch and the manifest hold the same records as before, value by value.

## artifact contract

### Files created

- none

### Files modified

- `tests/scripts/test_read_trace.py`

### Edits

1. **`tests/scripts/test_read_trace.py`**. Before the fixture `home` is changed, its files are kept to compare with:

```
uv run --project . python -m pytest tests/scripts/test_read_trace.py -k test_merge -q -p no:cacheprovider --basetemp="${TMPDIR:-/tmp}/launch-before-1004"
test "$(find "${TMPDIR:-/tmp}/launch-before-1004" -name '*.jsonl' | wc -l)" -ge 3
```

2. The fixture `home`, whole. New:

```python
APP = {"app_commit": "a", "kernel_commit": "k", "vocab_version": "0.23"}
CREATED = {"session_id": "s1", "driver": "d", "workspace_shape": "sandbox"}
OPENED = {"session_id": "s1", "name": None, "driver": "d"}
LAUNCH: dict[str, list[tuple[str, str, dict[str, object], int | None, int | None]]] = {
    "main": [
        ("APP_BOOTED", "00.000", APP, None, None),
        ("SERVER_SPAWNED", "00.100", {"pid": 1, "packaged": False}, None, None),
        ("WINDOW_OPENED", "00.300", {"cause": "boot"}, 1, None),
    ],
    "server": [
        ("SERVER_STARTED", "00.050", {"port": 9}, None, None),
        ("SESSION_CREATED", "02.000", CREATED, None, None),
        ("TURN_ACCEPTED", "04.000", {"session_id": "s1", "turn_index": 0}, None, None),
    ],
    "window": [
        ("WINDOW_BOOTED", "00.200", {"vocab_version": "0.23"}, 1, None),
        ("SESSION_OPEN_ACKED", "01.000", OPENED, 1, 1),
        ("TURN_ACK", "03.000", {"session_id": "s1"}, 1, 1),
        ("TRANSCRIPT_ROW_DRAWN", "03.100", {"seq": 1, "kind": "ModelReply"}, 1, 1),
        ("TRANSCRIPT_ROW_DRAWN", "03.200", {"seq": 7, "kind": "ModelReply"}, 1, 1),
    ],
}
FILES = {"main": "main.jsonl", "server": "server.jsonl", "window": "window-1.jsonl"}


@pytest.fixture
def home(tmp_path: Path) -> Path:
    for process, rows in LAUNCH.items():
        records = [
            _rec(process, number, name, f"2026-11-08T10:00:{second}Z", payload, window_id, pane_id)
            for number, (name, second, payload, window_id, pane_id) in enumerate(rows)
        ]
        _write(tmp_path / "electron" / "logs" / "traces" / "b1", FILES[process], records)
    session = tmp_path / "sessions" / "s1"
    session.mkdir(parents=True)
    (session / "manifest.json").write_text(
        json.dumps({"session_id": "s1", "record_root": str(session / "record")}), encoding="utf-8"
    )
    return tmp_path
```

3. The format:

```
uv run --project . ruff format tests/scripts/test_read_trace.py
```

### Content assertions

- The launch is the same, file by file:

```
uv run --project . python -m pytest tests/scripts/test_read_trace.py -k test_merge -q -p no:cacheprovider --basetemp="${TMPDIR:-/tmp}/launch-after-1004"
bash -c 'one() { find "$1" -path "*0/electron/logs/traces/b1" -type d | head -1; }; diff -r "$(one "${TMPDIR:-/tmp}/launch-before-1004")" "$(one "${TMPDIR:-/tmp}/launch-after-1004")"'
```

- `test "$(git diff HEAD --name-only | wc -l)" -eq 1`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/scripts/test_read_trace.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 14 and 18: what a launch held is data, and the fixture writes it.

## done criteria

The order of a launch's records can be read in one screen.

## notes

The number of a record in its file is its place in the table, as it was.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One fixture, one concept.
