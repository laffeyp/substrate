# Sprint 627 — `claude_token_texts.py` and `exception_repr_sites.py` open with one plain sentence

```yaml
---
id: 627
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Give `src/substrate/testing_support/claude_token_texts.py` and `src/substrate/testing_support/exception_repr_sites.py`, which have no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and the tests that import them pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/testing_support/claude_token_texts.py` (6 lines)
- `src/substrate/testing_support/exception_repr_sites.py` (16 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- No code changes. `CODE`, `PROSE` and `SEED` keep their values.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/testing_support/claude_token_texts.py`
- `src/substrate/testing_support/exception_repr_sites.py`

### Steps

1. In `src/substrate/testing_support/claude_token_texts.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3, which is blank, insert this one line. The blank line 3 then separates it from `CODE = ...`.

```python
"""Fixed code, prose and seed texts that the token-count tests measure."""
```

   The file is then 7 lines.

2. In `src/substrate/testing_support/exception_repr_sites.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3 (`from collections.abc import Iterable`), insert these two lines (the sentence, then a blank line):

```python
"""Lists the source lines that write an exception's repr, for tests that forbid it."""

```

   The file is then 18 lines.

### Content assertions

- `sed -n 3p src/substrate/testing_support/claude_token_texts.py` prints `"""Fixed code, prose and seed texts that the token-count tests measure."""`.
- `test -z "$(sed -n 4p src/substrate/testing_support/claude_token_texts.py)"` returns 0.
- `sed -n 5p src/substrate/testing_support/claude_token_texts.py | grep -q '^CODE = '` returns 0.
- `sed -n 3p src/substrate/testing_support/exception_repr_sites.py` prints `"""Lists the source lines that write an exception's repr, for tests that forbid it."""`.
- `test "$(wc -l < src/substrate/testing_support/claude_token_texts.py | tr -d ' ')" = 7 && test "$(wc -l < src/substrate/testing_support/exception_repr_sites.py | tr -d ' ')" = 18` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import ast; assert all(ast.get_docstring(ast.parse(open('src/substrate/testing_support/' + n).read())) for n in ('claude_token_texts.py', 'exception_repr_sites.py'))"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/testing_support/claude_token_texts.py src/substrate/testing_support/exception_repr_sites.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/testing_support/claude_token_texts.py src/substrate/testing_support/exception_repr_sites.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/testing_support/claude_token_texts.py src/substrate/testing_support/exception_repr_sites.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/test_token_count.py tests/kernel/test_errors_name_the_value.py tests/agents/patterns/test_coding_flow.py -q -m "not realmodel"`

## observation contract

- The pytest command passes as at `fbddbee4`. `sites_writing_a_repr` reads other files by path; its own file is not among them, so the new line changes no result.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, rows G3-3 and G3-4. Left without a card by Settled T3 of `DECK-chunk-2-testing-support.md`; this card meets its revisit condition. Chunk 1 Settled 5 and 9.
- Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
