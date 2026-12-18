# Sprint 626 — `claude_harness_lines.py` and `harness_stream_replay.py` open with one plain sentence

```yaml
---
id: 626
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4` as card 574 leaves `harness_stream_replay.py`: 574 (the models deck's row "+38") changes line 8, an import, and keeps the file's length. This card does not touch that line. No card before this one changes `claude_harness_lines.py`.

## scope

Give `src/substrate/testing_support/claude_harness_lines.py` and `src/substrate/testing_support/harness_stream_replay.py`, which have no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and the stream-parser tests that import them pass.

## prerequisites

- 574

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/testing_support/claude_harness_lines.py` (48 lines)
- `src/substrate/testing_support/harness_stream_replay.py` (18 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- No line other than the two inserted in each file changes; no code changes. The import of `CommandLineResponder` in `harness_stream_replay.py` stays as card 574 leaves it.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/testing_support/claude_harness_lines.py`
- `src/substrate/testing_support/harness_stream_replay.py`

### Steps

1. In `src/substrate/testing_support/claude_harness_lines.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3 (`from __future__ import annotations`), insert these two lines (the sentence, then a blank line):

```python
"""A scripted Claude harness stream, as JSON lines, and the texts it carries, for parser tests."""

```

   The file is then 50 lines.

2. In `src/substrate/testing_support/harness_stream_replay.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3 (`from __future__ import annotations`), insert these two lines:

```python
"""A command-line Responder that replays a recorded harness stream from `harness_streams/`."""

```

   The file is then 20 lines.

### Content assertions

- `sed -n 3p src/substrate/testing_support/claude_harness_lines.py` prints `"""A scripted Claude harness stream, as JSON lines, and the texts it carries, for parser tests."""`.
- `sed -n 3p src/substrate/testing_support/harness_stream_replay.py` prints this line:

```text
"""A command-line Responder that replays a recorded harness stream from `harness_streams/`."""
```

- `test "$(wc -l < src/substrate/testing_support/claude_harness_lines.py | tr -d ' ')" = 50 && test "$(wc -l < src/substrate/testing_support/harness_stream_replay.py | tr -d ' ')" = 20` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import ast; assert all(ast.get_docstring(ast.parse(open('src/substrate/testing_support/' + n).read())) for n in ('claude_harness_lines.py', 'harness_stream_replay.py'))"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/testing_support/claude_harness_lines.py src/substrate/testing_support/harness_stream_replay.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/testing_support/claude_harness_lines.py src/substrate/testing_support/harness_stream_replay.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/testing_support/claude_harness_lines.py src/substrate/testing_support/harness_stream_replay.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_stream_parsers_reasoning.py tests/agents/models/test_stream_parsers.py -q`

## observation contract

- The pytest command passes as after card 574; three tests of `test_stream_parsers.py` skip unless `SUBSTRATE_LIVE_DRIVER_TESTS=1`, as before.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, rows G3-2 and G3-5. Left without a card by Settled T3 of `DECK-chunk-2-testing-support.md`; this card meets its revisit condition. Chunk 1 Settled 5 and 9.
- Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
