# Sprint 241 — the pipeline reference topology and the walkthrough runner each open with one plain sentence

```yaml
---
id: 241
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Replace the module docstrings of `src/substrate/examples/spec_references/pipeline.py` (35 lines citing "product §8; §0.1" and "stage 5 of the substrate refactor") and `src/substrate/examples/spec_references/walkthrough.py` (17 lines citing "product §8" and naming the module path `examples.spec_references.walkthrough`, which does not exist) with one plain sentence each. The property to check: each module docstring is one line, equal to the sentence below, and the reference-topology tests pass.

## prerequisites

- none. Deck order: after 240.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/spec_references/pipeline.py` (273 lines)
- `src/substrate/examples/spec_references/walkthrough.py` (204 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2 of each file, the licence header, are not changed. Neither file has a NOTE comment.
- Only the module docstrings change. The usage string printed by `walkthrough.main` (line 185 before the change) is code, not a docstring, and stays.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/spec_references/pipeline.py`
- `src/substrate/examples/spec_references/walkthrough.py`

### Steps

1. In `pipeline.py`, replace lines 3–37.

   Old:

```python
"""R-2 — Pipeline with structured error cascade + halt-with-resume (product §8; §0.1), as a frozen
typed ``Topology`` declaration.

This is the integrated error-handling demonstration, run on a PERSISTENT bus so the halt-with-resume
crosses a process boundary. It exercises, on its OWN run record, every mechanism it names:

  1. ProducerEmittedInvalidEvent — the transform stage, on its FIRST attempt at the seeded fault
     row, emits an UNDECLARED event kind. The bus boundary rejects it: no fabricated Transformed
     reaches the log, a substrate.ProducerEmittedInvalidEvent is sequenced instead.
  2. Retry enriched via a Route — a Route subscribed to ProducerEmittedInvalidEvent stages the
     failure reason into a Slot; the retry Trigger's input reads that staged reason and re-fires the
     transform with attempt=2, which succeeds.
  3. RetryExhausted escalation — a per-row invalid-count View bounds retries. Past the cap, the
     retry Trigger stops and an escalation Trigger fires an escalator Producer that emits a
     RetryExhausted application event.
  4. input raise -> InputBuildFailed — a deliberately malformed row makes a guarded input mapping
     raise; the kernel records substrate.InputBuildFailed (no Producer starts) rather than crashing.
  5. pause_await_input -> resume — RetryExhausted trips a pause_await_input TerminationPolicy: the
     run PAUSES awaiting a human decision. A resume injects an OperatorOverride event that fires a
     recovery Producer and the run finalises. Because the bus is persistent, the pause survives a
     process restart.

Converted from the builder-function form at stage 5 of the substrate refactor. The events equal the
pre-conversion builder's under the Golden Master comparator with a derived-name map (only derived
names and ``fingerprint.qualname`` differ). No part is named by an author string: the Producers
derive their kinds from their bodies (``parse``, ``transform``, ``escalate``, ``recover``), the View
from its type (``invalid-by-row``), the Slot from its type (``failure-reason``), and the Triggers
and the Route as ``<what-it-starts-or-stages>-on-<event>``. The retry and escalate Triggers
subscribe to the reserved lifecycle kind ``substrate.ProducerEmittedInvalidEvent`` by naming its
``lifecycle.ProducerEmittedInvalidEvent`` Struct (declared ``external``), which the declaration
layer resolves through the Struct's ``wire_kind``.

CI mode uses deterministic stand-ins so the whole cascade is reproducible; the walkthrough swaps a
real local LLM into the transform stage.
"""
```

   New:

```python
"""Reference topology for a pipeline whose invalid emissions retry, escalate, pause and resume."""
```

   The file becomes 239 lines; line 4 is blank and line 5 is `from __future__ import annotations`.

2. In `walkthrough.py`, replace lines 3–19.

   Old:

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
"""Runs the three reference topologies with local Ollama models and prints what each showed."""
```

   The file becomes 188 lines; line 4 is blank and line 5 is `from __future__ import annotations`.

### Content assertions

- `sed -n 3p src/substrate/examples/spec_references/pipeline.py` prints `"""Reference topology for a pipeline whose invalid emissions retry, escalate, pause and resume."""`.
- `test "$(wc -l < src/substrate/examples/spec_references/pipeline.py | tr -d ' ')" = 239` returns 0.
- `sed -n 3p src/substrate/examples/spec_references/walkthrough.py` prints `"""Runs the three reference topologies with local Ollama models and prints what each showed."""`.
- `test "$(wc -l < src/substrate/examples/spec_references/walkthrough.py | tr -d ' ')" = 188` returns 0.
- `sed -n 5p src/substrate/examples/spec_references/pipeline.py` and `sed -n 5p src/substrate/examples/spec_references/walkthrough.py` each print `from __future__ import annotations`.
- `sh -c "! grep -qiE '§|stage 5' src/substrate/examples/spec_references/pipeline.py src/substrate/examples/spec_references/walkthrough.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/spec_references/pipeline.py src/substrate/examples/spec_references/walkthrough.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/spec_references/pipeline.py src/substrate/examples/spec_references/walkthrough.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/spec_references/pipeline.py src/substrate/examples/spec_references/walkthrough.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/spec_references -q`
- `sh -c "uv run --locked --extra dev --python 3.12 python -m substrate.examples.spec_references.walkthrough > /dev/null; test \$? -eq 64"` (the runner imports, prints its usage and exits 64 with no arguments)

## observation contract

- The pytest command reports `4 passed`, as at `fbddbee4`.
- No record changes by design: a module docstring is in no record. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the licence header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Plan, pass 1, "Docstrings"; deck-chunk-1 Settled 9.
- The runner runs as `python -m substrate.examples.spec_references.walkthrough`; the old docstring and the usage string at line 185 name `examples.spec_references.walkthrough`. The usage string is printed output, so changing it is a behavior change outside pass 1 (plan: "Behavior unchanged"); this deck's "Outside this deck's files and concerns" records it for pass 4, which gives each example its own flags.
- `W505` holds docstrings to 100 columns; the new lines are 98 and 95.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
