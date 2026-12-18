# Sprint 451 — the command-line model tests move to `tests/models/command_line/`

---
id: 451
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move the five `test_command_line_*.py` and the two `test_stream_parsers*.py` files of `tests/agents/models/` to `tests/models/command_line/`. The checkable property: pytest collects 30 tests from the seven files before and after, and they pass.

## prerequisites

- cards 001–435

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Tests (rule 10)"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no test is removed, skipped or weakened
- no line of any file changes

## artifact contract

### Files created

- none

### Files modified

- seven files move to `tests/models/command_line/`

### Edits

**1.** Before the move, this returns 0:

```sh
sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/agents/models/test_command_line_and_ollama_responders.py tests/agents/models/test_command_line_prompt_on_standard_input.py tests/agents/models/test_command_line_responder_cancel.py tests/agents/models/test_command_line_responder_errors.py tests/agents/models/test_command_line_responder_working_folder.py tests/agents/models/test_stream_parsers.py tests/agents/models/test_stream_parsers_reasoning.py | grep -c "::")" = 30'
```

**2.** Move:

```sh
mkdir -p tests/models/command_line
git mv tests/agents/models/test_command_line_and_ollama_responders.py tests/agents/models/test_command_line_prompt_on_standard_input.py tests/agents/models/test_command_line_responder_cancel.py tests/agents/models/test_command_line_responder_errors.py tests/agents/models/test_command_line_responder_working_folder.py tests/agents/models/test_stream_parsers.py tests/agents/models/test_stream_parsers_reasoning.py tests/models/command_line/
```

### Content assertions

- `sh -c 'test "$(git ls-files tests/models/command_line | wc -l | tr -d " ")" = 7'` returns 0

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/models/command_line | grep -c "::")" = 30'`
- `RUN ruff check tests/models/command_line`
- `RUN ruff format --check tests/models/command_line`
- `RUN ruff check --config ruff-form.toml tests/models/command_line`
- `RUN pytest tests/models/command_line`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The seven files sit in `tests/models/command_line/`, 30 tests are collected, and all pass or skip as before.

## notes

`test_command_line_and_ollama_responders.py` covers both adapters; the form's pattern `test_command_line_*.py` places it here. Three live runs in `test_stream_parsers.py` skip by themselves, as they do today.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] One concept; a folder move may exceed two files.
