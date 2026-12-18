# Sprint 473 — a substrate-ui test names the moved substrate test

---
id: 473
status: pending
phase: 1
pass_kind: docs
---

## scope

The docstring of `../substrate-ui/tests/orchestration/drivers/test_context_tokens_lookup_real_model.py` names substrate's `tests/agents/models/test_ollama_context_tokens.py`, which card 452 moved. The line takes the new path. The checkable property: the path in the docstring exists.

## prerequisites

- 452 (the move), 470 (the branch)

## where this card runs

This card changes one file in `../substrate-ui` and is committed there, on the branch `pass1-run2` that card 470 cut from its HEAD. From the root of the substrate repository:

```sh
cd ../substrate-ui
git switch pass1-run2
```

Every command below runs in `../substrate-ui`.

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../substrate-ui/tests/orchestration/drivers/test_context_tokens_lookup_real_model.py`

## signal contract

### Emits

- none — documentation

### Consumes

- the context files

### Invariants

- no code changes, and no test is removed, skipped or weakened

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/tests/orchestration/drivers/test_context_tokens_lookup_real_model.py`

### Edits

Lines 5–6, old:

```python
The unit tests at `tests/agents/models/test_ollama_context_tokens.py` monkey-patch `httpx` so
they run in CI without a daemon. This suite runs the same read against a REAL
```

New:

```python
The unit tests at `../substrate/tests/models/ollama/test_ollama_context_tokens.py` monkey-patch
`httpx` so they run in CI without a daemon. This suite runs the same read against a REAL
```

### Content assertions

Each returns 0.

- `test -f ../substrate/tests/models/ollama/test_ollama_context_tokens.py`
- `sh -c '! git grep -nE "tests/agents/(models|tools|tool_loop|patterns)/" -- tests daemon topologies launch command_line scripts'`

### Command exit codes

Each returns 0.

- `uv run --project . ruff check tests/orchestration/drivers/test_context_tokens_lookup_real_model.py`
- `uv run --project . ruff format --check tests/orchestration/drivers/test_context_tokens_lookup_real_model.py`
- `uv run --project . python -m pytest --collect-only -q -p no:cacheprovider tests/orchestration/drivers/test_context_tokens_lookup_real_model.py`

Commit in `../substrate-ui`, through its hook:

```sh
git add tests/orchestration/drivers/test_context_tokens_lookup_real_model.py
git commit -m "pass 1, card 473: a test docstring names the moved substrate test"
```

## observation contract

Not required: `pass_kind: docs`.

## done criteria

The docstring names a file that exists.

## notes

The file's tests call a live Ollama model, so the card collects them and does not run them. The rest of the docstring waits for pass 5, which organizes substrate-ui.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
