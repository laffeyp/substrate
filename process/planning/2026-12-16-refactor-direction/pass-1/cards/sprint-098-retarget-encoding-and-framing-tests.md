# Sprint 098 — `tests/record/test_encoding.py` and `tests/record/test_framing.py` import from the new places

```yaml
---
id: 098
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the import in `tests/record/test_encoding.py` that names `substrate._support.encoding`, and the two in `tests/record/test_framing.py` that name `substrate._support.errors` or `substrate._support.encoding` (the second inside a test function), so each names the module that holds the thing when pass 1 ends: `substrate.encoding` and `substrate.exceptions`. The property to check: neither file contains `substrate._support`, and both still collect and pass the same 22 tests.

## prerequisites

- 001 (`CRCMismatchError`, `FrameTooLargeError`, `TornFrameError` in `substrate.exceptions`)
- 005 (`canonical_bytes`, `content_hash`, `sha256_hex`, `to_canonical_builtins` in `substrate.encoding`), 006 (`NonCanonicalValueError` defined in `substrate.exceptions` and imported back by `substrate.encoding` as `NonCanonicalValueError as NonCanonicalValueError`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_encoding.py` (74 lines)
- `tests/record/test_framing.py` (159 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change; each file keeps its line count (74 and 159).
- No test is removed, skipped or renamed: `test_encoding.py` keeps its nine test functions, `test_framing.py` its thirteen (one a `hypothesis` property).
- In `test_encoding.py`, the four names inside the parentheses of lines 9–14 (lines 10–13) and line 15 (`from substrate.event import Event, ProducerRef`) stay. In `test_framing.py`, line 9 (`import substrate.record.framing as framing`) and the function-local `import rfc8785` (line 101) stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_encoding.py`
- `tests/record/test_framing.py`

### Steps

1. In `tests/record/test_encoding.py`, change line 9, the first line of a parenthesised import of four names that closes with `)` at line 14. Lines 10–14 stay.

   Old:

```python
from substrate._support.encoding import (
```

   New:

```python
from substrate.encoding import (
```

2. In `tests/record/test_framing.py`, change line 10.

   Old:

```python
from substrate._support.errors import CRCMismatchError, FrameTooLargeError, TornFrameError
```

   New:

```python
from substrate.exceptions import CRCMismatchError, FrameTooLargeError, TornFrameError
```

3. In the same file, change line 103, inside `test_crc_splice_is_byte_identical_to_full_reencode`. It is indented four spaces.

   Old:

```python
    from substrate._support.encoding import to_canonical_builtins
```

   New:

```python
    from substrate.encoding import to_canonical_builtins
```

### Content assertions

- `sh -c "! grep -q 'substrate\._support' tests/record/test_encoding.py tests/record/test_framing.py"` returns 0.
- `sed -n '9p' tests/record/test_encoding.py` prints `from substrate.encoding import (`.
- `sed -n '10p' tests/record/test_encoding.py` prints `    NonCanonicalValueError,`.
- `grep -c '^from substrate.exceptions import CRCMismatchError, FrameTooLargeError, TornFrameError$' tests/record/test_framing.py` prints `1`.
- `grep -c '^    from substrate.encoding import to_canonical_builtins$' tests/record/test_framing.py` prints `1`.
- `test "$(wc -l < tests/record/test_encoding.py)" -eq 74 && test "$(wc -l < tests/record/test_framing.py)" -eq 159` returns 0.
- `grep -cE '^def test_' tests/record/test_encoding.py` prints `9`; the same for `tests/record/test_framing.py` prints `13`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_encoding.py tests/record/test_framing.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_encoding.py tests/record/test_framing.py -q` reports `22 passed`.
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

Neither test file names `substrate._support`, both pass their 22 tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `test_encoding.py` takes `NonCanonicalValueError` from `substrate.encoding` with the three functions, as it took all four from `_support.encoding`. Card 006 defines the class in `substrate.exceptions` and has `substrate.encoding` import it back under its own name, so the name is one object either way and the import stays one statement (the deck's rule for this range: `._support.encoding` → `substrate.encoding`).
- The docstring of `test_encoding.py` names `src/substrate/encoding.py`, which is the module's path from card 005 on; it is left as it is.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
