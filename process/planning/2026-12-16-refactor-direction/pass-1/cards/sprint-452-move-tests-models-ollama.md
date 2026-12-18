# Sprint 452 — the Ollama tests move to `tests/models/ollama/`

---
id: 452
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move the seven `test_ollama_*.py` files of `tests/agents/models/` to `tests/models/ollama/`. The checkable property: pytest collects 51 tests from the seven files before and after, they pass, and `tests/agents/models/` holds no tracked file.

## prerequisites

- 450, 451 (they move the other files of `tests/agents/models/`)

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

- seven files move to `tests/models/ollama/`

### Edits

**1.** Before the move, this returns 0:

```sh
sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/agents/models | grep -c "::")" = 51'
```

**2.** Move:

```sh
mkdir -p tests/models/ollama
git mv tests/agents/models/test_ollama_connection.py tests/agents/models/test_ollama_context_tokens.py tests/agents/models/test_ollama_context_truncation_real_model.py tests/agents/models/test_ollama_reasoning_effort.py tests/agents/models/test_ollama_request.py tests/agents/models/test_ollama_stream.py tests/agents/models/test_ollama_stream_tools.py tests/models/ollama/
```

### Content assertions

Each returns 0.

- `sh -c 'test "$(git ls-files tests/models/ollama | wc -l | tr -d " ")" = 7'`
- `sh -c 'test -z "$(git ls-files tests/agents/models)"'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/models/ollama | grep -c "::")" = 51'`
- `RUN ruff check tests/models/ollama`
- `RUN ruff format --check tests/models/ollama`
- `RUN ruff check --config ruff-form.toml tests/models/ollama`
- `RUN pytest tests/models/ollama -m "not realmodel"`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The seven files sit in `tests/models/ollama/`, 51 tests are collected, and those that need no live model pass.

## notes

`test_ollama_context_truncation_real_model.py` is marked `realmodel` and calls a live model; its two tests are collected here and run in the full suite at the close of the pass.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] One concept; a folder move may exceed two files.
