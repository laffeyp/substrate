# Sprint 583 — the topology and tool-loop guides import from substrate.language_models

```yaml
---
id: 583
status: pending
phase: 1
pass_kind: docs
---
```

Kind: retarget (docs). Models deck row +47. Written against substrate `fbddbee4` as cards 369–391 leave the package; no card at or after 229 changes either guide (card 170, which changed `adding-a-topology.md`, is merged at `fbddbee4`).

## scope

Change every name of the model-adapter package in `docs/adding-a-topology.md` (lines 45, 46, 163) and `docs/tool-loop/tool-loop-agent.md` (lines 42, 95, 243) to `substrate.language_models`. Lines 42 and 243 of the tool-loop guide name the package by its name before `models`, `adapters`; they name the same home and change with the rest. The property to check: neither guide names `substrate.models` or `adapters`, and every import their Python blocks show resolves (`tests/library/test_guides_import.py`).

## prerequisites

- 391 (and through it 375, 377, 385)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `docs/adding-a-topology.md` (184 lines)
- `docs/tool-loop/tool-loop-agent.md` (243 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the six lines named change.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `docs/adding-a-topology.md`
- `docs/tool-loop/tool-loop-agent.md`

### Steps

1. In `docs/adding-a-topology.md`, replace lines 45–46 (inside the Python block of `review_poll.py`).

   Old:

```python
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import ModelRequest, Responder
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
from substrate.language_models.model_call import ModelRequest, Responder
```

2. In the same file, line 163, replace the opening clause only.

   Old (the start of the line):

```markdown
`OllamaResponder` is in `substrate.models.ollama.responder`.
```

   New:

```markdown
`OllamaResponder` is in `substrate.language_models.ollama.responder`.
```

   The rest of the line, from ` It sets \`think=False\`` to the end, stays.

3. In `docs/tool-loop/tool-loop-agent.md`, line 42, replace one span.

   Old:

```markdown
**The model seam** is a `Responder` (`substrate.adapters` — `OllamaResponder` for a real local LLM,
```

   New:

```markdown
**The model seam** is a `Responder` (`substrate.language_models` — `OllamaResponder` for a real local LLM,
```

4. In the same file, replace line 95 (inside the Python block of "Run it — from Python").

   Old:

```python
from substrate.models.ollama.responder import OllamaResponder
```

   New:

```python
from substrate.language_models.ollama.responder import OllamaResponder
```

5. In the same file, replace line 243.

   Old:

```markdown
`topologies/tool_loop/{__init__,tools}.py`, `adapters/models.py`, `scripts/run_tool_agent.py`.*
```

   New:

```markdown
`topologies/tool_loop/{__init__,tools}.py`, `language_models/`, `scripts/run_tool_agent.py`.*
```

### Content assertions

- `sh -c "! grep -qE 'substrate\.models|adapters' docs/adding-a-topology.md docs/tool-loop/tool-loop-agent.md"` returns 0.
- `grep -c 'substrate\.language_models' docs/adding-a-topology.md` prints `3`.
- `grep -c 'language_models' docs/tool-loop/tool-loop-agent.md` prints `3`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/library/test_guides_import.py -q`

No `ruff` or `mypy` command: the card changes no Python file.

## observation contract

- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both guides name `substrate.language_models` wherever they named the adapter package, and the command above returns 0.

## notes

- Inventory I-7 (non-Python files naming the path). Lines 42 and 243 of `tool-loop-agent.md` were found by reading the file, not by the inventory's search `substrate[./]models`: they name the package as `adapters`, its name before sprint 522 renamed it `models` (`process/WORKING_AGREEMENT.md`, hand-author log, 2026-12-04).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
