# Sprint 311 — the tool-argument helpers open with one plain sentence

```yaml
---
id: 311
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes `src/substrate/testing_support/tool_arguments.py`.

## scope

Replace the module docstring of `src/substrate/testing_support/tool_arguments.py` (9 lines, citing "sprints 431-437" and "sprint 437") with one plain sentence saying what the file does. The property to check: the module docstring is one line equal to the sentence below, and the tests that import the file pass.

## prerequisites

- none
- Deck order: after 310.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/testing_support/tool_arguments.py` (131 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the licence header, are not changed. The file has no NOTE comment.
- Nothing after the docstring changes: the blank line and `from __future__ import annotations` follow it unchanged.
- The fixture `tests/fixtures/tool_schemas_437.json`, which the old docstring names, is not changed or renamed: its name holds the number, and renaming a fixture is not a docstring change (chunk-1 card 228 left it the same way).
- No other file changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/testing_support/tool_arguments.py`

### Steps

1. In `src/substrate/testing_support/tool_arguments.py`, replace lines 3–11.

   Old:

```python
"""Doubles for a tool migrated to a typed args Struct (sprints 431-437).

A migrated tool's recorded `ToolCall.args` stays the positional list.
`assert_schema_matches_literal` pins `arguments_schema(tool.args_type)` to the tool's entry in the
schema fixture it is given (`tests/fixtures/tool_schemas_437.json`), the schema literal as it
stood before sprint 437 removed it. `observe` runs a model's named
arguments through `parse_tool_call` and the tool, and returns the recorded list with the result or
the exception type and text.
"""
```

   New:

```python
"""Helpers that check a tool's typed arguments: schema, decoding, recorded form and outcome."""
```

   The file goes from 131 to 123 lines.

### Content assertions

- `sed -n 3p src/substrate/testing_support/tool_arguments.py` prints `"""Helpers that check a tool's typed arguments: schema, decoding, recorded form and outcome."""`.
- `test "$(wc -l < src/substrate/testing_support/tool_arguments.py | tr -d ' ')" = 123` returns 0.
- `sh -c "! grep -qi 'sprint' src/substrate/testing_support/tool_arguments.py"` returns 0.
- `sed -n 5p src/substrate/testing_support/tool_arguments.py` prints `from __future__ import annotations`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/testing_support/tool_arguments.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/testing_support/tool_arguments.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/testing_support/tool_arguments.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tools/test_argument_decode.py tests/agents/tools/test_bash_arguments.py tests/agents/tools/test_fetch_and_calculator_arguments.py tests/agents/tools/test_read_tool_arguments.py tests/agents/tools/test_edit_and_write_arguments.py tests/agents/tools/test_tool_schemas.py -q`

## observation contract

- The pytest command reports `220 passed`, as at `fbddbee4`. These six modules import the helpers that read the schema fixture and record a call (`assert_schema_matches_literal`, `golden_tool_schema`, `observe`, `positional`, `at_root`, `mask_root`); found with `git grep -n 'testing_support.tool_arguments' -- tests`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The file opens, after the licence header, with one plain sentence saying what it does, and every command above returns 0.

## notes

- Deck `DECK-chunk-2-testing-support.md`, instance D3. The sentence says what the file does when pass 1 ends (chunk-1 deck, Settled 9).
- Another second-half chunk may retarget lines 23–30 (`substrate.tools.tool`, `substrate.tools.tool_arguments`). This card quotes only the docstring; if such a card changes the number of import lines, the line count above moves by the same amount.
- `W505` holds docstrings to 100 columns; the new line is 95 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
