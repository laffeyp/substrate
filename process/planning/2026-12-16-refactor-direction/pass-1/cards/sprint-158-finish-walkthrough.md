# Sprint 158 — `spec_references/walkthrough.py` meets the form

---
id: 158
status: pending
phase: 1
pass_kind: architecture
---

## scope

In `src/substrate/examples/spec_references/walkthrough.py`, replace the docstring with one plain sentence and import the four kind strings from `substrate.event.kinds`. The property to check: the module does not name `substrate._support`.

## prerequisites

- The `core` card (001–060) that defines the kind strings in `src/substrate/event/kinds.py`

## context_files

- `sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Imports of `_support` outside the library"
- `src/substrate/examples/spec_references/walkthrough.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- Only the docstring and one import line change; the usage text the command prints stays.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/spec_references/walkthrough.py`, lines 3–19. Old:

```python
"""Walkthrough-mode runner for the reference topologies (product §8).

`python -m examples.spec_references.walkthrough <r1|r2|r3> <root> [<inner_root>]` runs a reference
topology in WALKTHROUGH mode — with REAL local LLMs via the openai-compat adapter (Ollama at
http://localhost:11434/v1) — and prints what it demonstrated. This is the mode that proves
the CLAIM each topology exists for (real adjudication in R-1, a real model's structured-error
behavior in R-2, real code-synthesis with cross-chunk overlap in R-3), as opposed to CI mode
(deterministic stand-ins, proves only the wiring). The spec requires both; CI mode alone
"sanitizes away the thing each topology exists to demonstrate."

Models (LOCAL only; cloud models avoided): `llama3.2:1b` for the weak ensemble members and
the R-2 transform; `huihui_ai/qwen2.5-coder-abliterate:7b` as the R-1 adjudicator and the
R-3 writer. Inputs are kept SMALL — this is a demonstration on the operator's machine, not a
benchmark. Requires the `openai-compat` extra (httpx) and a running Ollama with those models.

Documented runs (record roots + what each demonstrated) live in docs/walkthroughs/.
"""
```

New:

```python
"""Runs one of the three reference topologies with local Ollama models and prints what it did."""
```

- The same file, line 27 as it stands before the edit above. Old:

```python
from substrate._support.kinds import (
```

New:

```python
from substrate.event.kinds import (
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/examples/spec_references/walkthrough.py"`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.examples.spec_references.walkthrough"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/spec_references/walkthrough.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/spec_references/walkthrough.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/spec_references/walkthrough.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/spec_references/walkthrough.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "spec_references/walkthrough.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_installed_public_examples.py` returns 0

## done criteria

The module opens with one plain sentence, imports the kind strings from their home, and imports cleanly from the installed wheel.

## notes

`tests/test_installed_public_examples.py:61` is the one test that imports this module. Its command needs a live Ollama, so no test runs it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
