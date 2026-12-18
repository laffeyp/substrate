# Sprint 450 — the shared model tests move to `tests/models/`

---
id: 450
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move the nine files of `tests/agents/models/` that the form does not give to `command_line/` or `ollama/`, and `tests/agents/test_token_count.py`, to `tests/models/`. The checkable property: pytest collects 47 tests from the ten files before and after, and they pass.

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

- ten files move to `tests/models/`

### Edits

**1.** Before the move, this returns 0:

```sh
sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/agents/models/test_capability_protocols.py tests/agents/models/test_ensemble.py tests/agents/models/test_metadata_probes.py tests/agents/models/test_metering.py tests/agents/models/test_model_request.py tests/agents/models/test_rate_limit.py tests/agents/models/test_respond_seam.py tests/agents/models/test_responder_protocol.py tests/agents/models/test_system_channel_requests.py tests/agents/test_token_count.py | grep -c "::")" = 47'
```

**2.** Move:

```sh
mkdir -p tests/models
git mv tests/agents/models/test_capability_protocols.py tests/agents/models/test_ensemble.py tests/agents/models/test_metadata_probes.py tests/agents/models/test_metering.py tests/agents/models/test_model_request.py tests/agents/models/test_rate_limit.py tests/agents/models/test_respond_seam.py tests/agents/models/test_responder_protocol.py tests/agents/models/test_system_channel_requests.py tests/agents/test_token_count.py tests/models/
```

### Content assertions

- `sh -c 'test "$(ls tests/models/test_*.py | wc -l | tr -d " ")" = 10'` returns 0

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/models/test_capability_protocols.py tests/models/test_ensemble.py tests/models/test_metadata_probes.py tests/models/test_metering.py tests/models/test_model_request.py tests/models/test_rate_limit.py tests/models/test_respond_seam.py tests/models/test_responder_protocol.py tests/models/test_system_channel_requests.py tests/models/test_token_count.py | grep -c "::")" = 47'`
- `RUN ruff check tests/models`
- `RUN ruff format --check tests/models`
- `RUN ruff check --config ruff-form.toml tests/models`
- `RUN pytest tests/models`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The ten files sit in `tests/models/`, 47 tests are collected, and all pass.

## notes

No file imports any of the ten, and none finds a path by its own depth.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] One concept; a folder move may exceed two files.
