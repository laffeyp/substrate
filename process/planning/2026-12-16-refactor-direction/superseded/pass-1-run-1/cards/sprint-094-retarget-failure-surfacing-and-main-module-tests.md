# Sprint 094 — `tests/command_line/test_failure_surfacing.py` and `tests/command_line/test_main_module.py` import from the new places

```yaml
---
id: 094
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the three places in the two files that name `substrate.producer.definition` so each names `substrate.producer`: the module-level import of `tests/command_line/test_failure_surfacing.py`, the line of its string `_BROKEN` (a topology module the tests write to disk and run through the command line), and the module-level import of `tests/command_line/test_main_module.py`. The property to check: neither file contains `producer.definition`, as an import or as text, and both still collect and pass the same eleven tests, the pinned frame stream of `test_cli_failure_frame_stream_is_pinned` among them.

## prerequisites

- 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/command_line/test_failure_surfacing.py` (156 lines)
- `tests/command_line/test_main_module.py` (82 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the three lines below change; each file keeps its line count (156 and 82).
- No test is removed, skipped or renamed: `test_failure_surfacing.py` keeps its nine test functions, `test_main_module.py` its two.
- The committed fixture `tests/fixtures/characterization/cli_failure.frames.json` is not changed; the run that `_BROKEN` describes records the same frames (the fingerprint it pins is the qualname set at line 60, `build.<locals>.<lambda>`).
- The other lines of `_BROKEN` (lines 44–45 and 47–66) stay, and so do lines 15 and 17–22 of `test_failure_surfacing.py` and lines 17–19 of `test_main_module.py`.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/command_line/test_failure_surfacing.py`
- `tests/command_line/test_main_module.py`

### Steps

1. In `tests/command_line/test_failure_surfacing.py`, change line 16 (a module-level import) and line 46 (a line of the string `_BROKEN`, at column 0). Both read the same.

   Old (each of lines 16 and 46):

```python
from substrate.producer.definition import Producer
```

   New (each of lines 16 and 46):

```python
from substrate.producer import Producer
```

2. In `tests/command_line/test_main_module.py`, change line 16.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

### Content assertions

- `sh -c "! grep -q 'producer\.definition' tests/command_line/test_failure_surfacing.py tests/command_line/test_main_module.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' tests/command_line/test_failure_surfacing.py` prints `2` (lines 16 and 46).
- `grep -c '^from substrate.producer import Producer$' tests/command_line/test_main_module.py` prints `1`.
- `git diff --quiet -- tests/fixtures/characterization/cli_failure.frames.json` returns 0.
- `test "$(wc -l < tests/command_line/test_failure_surfacing.py)" -eq 156 && test "$(wc -l < tests/command_line/test_main_module.py)" -eq 82` returns 0.
- `grep -cE '^def test_' tests/command_line/test_failure_surfacing.py` prints `9`; the same for `tests/command_line/test_main_module.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/command_line/test_failure_surfacing.py tests/command_line/test_main_module.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/command_line/test_failure_surfacing.py tests/command_line/test_main_module.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line/test_failure_surfacing.py tests/command_line/test_main_module.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line/test_failure_surfacing.py tests/command_line/test_main_module.py -q` reports `11 passed`. `test_cli_failure_frame_stream_is_pinned` writes `_BROKEN` to disk, runs it through `substrate run`, and compares the record with `cli_failure.frames.json`; it passing shows the changed string line loads and records the same frames.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `producer.definition`, both pass their eleven tests with the CLI-failure fixture unchanged, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. Line 46 is text inside `_BROKEN`, at column 0; search B1 of chunk 1b counted such lines among the import lines of `producer.definition`, and the remove card 124 searches `tests` for the text, so it changes here with the real import.
- `test_main_module.py` runs `python -m substrate replay` in a subprocess; nothing in it names a chunk-1 path but line 16.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
