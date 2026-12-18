---
id: 191
status: pending
phase: 1
pass_kind: docs
---

# Sprint 191 — finish token_count

## scope

Finish `src/substrate/models/token_count.py`: it opens with one plain sentence that says what the module does. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/models/token_count.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No code line changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/token_count.py`

### Edits

**`src/substrate/models/token_count.py`**, lines 3–16. Old:

```
"""A prompt's tokens, counted (session vocabulary § AG, K352).

The history window plans with these counts: each turn, each tool result's saving, the head, and
`PromptComposed.total_tokens`. The tokenizer is Anthropic's earlier published Claude tokenizer
(`tokenizers/claude-tokenizer.json`, MIT; see `tokenizers/LICENSE`), read from the package, so a
count is the same live and on replay.

Claude's current models use a tokenizer Anthropic does not publish. Measured on 2026-11-14 against
Claude Code's exact first-call counts (Claude Opus 5.5, its own overhead taken off), this
tokenizer's count times 1.43 to 1.50 gave Claude's: 1.497 and 1.461 on Python and TypeScript, 1.434
and 1.425 on English prose. A session whose driver speaks Claude Code's stream multiplies by
`CLAUDE_FACTOR`, the top of that range. Research:
`substrate-ui/process/planning/2026-11-12-continue-a-session/RESEARCH-2026-11-14-token-counting.md`.
"""
```

New:

```
"""Counts the tokens of a text with the published Claude tokenizer stored beside this module."""
```

### Content assertions

- `grep -qxF '"""Counts the tokens of a text with the published Claude tokenizer stored beside this module."""' src/substrate/models/token_count.py`
- `grep -qxF 'CLAUDE_FACTOR: Final[float] = 1.50' src/substrate/models/token_count.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models/token_count.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/models/token_count.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/models/token_count.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models/token_count.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "models/token_count.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/test_token_count.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

The module opens with its one sentence, and the checks above exit 0.

## notes

The measurements behind `CLAUDE_FACTOR` are in the research note the old docstring cites, in substrate-ui's `process/planning/2026-11-12-continue-a-session/`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
