# Sprint 143 — `conversation/engine.py` meets the form

---
id: 143
status: pending
phase: 1
pass_kind: architecture
---

## scope

In `src/substrate/examples/conversation/engine.py`, replace the docstring with one plain sentence, import `RegistrationError` from `substrate.exceptions`, and import `ViewName` from `substrate.view.definition`. The property to check: the module names neither `substrate._support` nor `topology.registration`.

## prerequisites

- The `core` cards (001–060) that define `RegistrationError` in `src/substrate/exceptions.py` and `ViewName` in `src/substrate/view/definition.py`

## context_files

- `sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, sections "Errors (rule 6)" and "Placement of the rest of `_support/` (rule 7)"
- `src/substrate/examples/conversation/engine.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- Only the docstring and import lines change; no Producer, Trigger, Route or View changes, so no run record changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/conversation/engine.py`, lines 3–31. Old:

```python
"""Conversation topology — the general N-speaker turn-based substrate (Wave 13).

The shape every conversation demo lifted from the recursive_strategy_refinment precursor
(debate, prisoner's dilemma, intel asymmetry, natural conversation) instantiates: N speaker
Producers take turns; each reads the transcript-so-far and emits one Turn; a round-robin
Trigger fires the next speaker; the run is bounded by a round budget and ended early when any
speaker emits Converged. The precursor hand-rolled this as a cascade scheduler; here it falls
out of Producers + one Trigger per speaker + a transcript View + a threshold termination.

Demos are thin configs over this: debate = two opposing-stipulated responders; prisoner's
dilemma = two responders with asymmetric payoff prompts; intel asymmetry = two responders with
private-knowledge inputs. The system prompts live with each demo; this module is the substrate.

Determinism note: this is TURN-BASED (speaker k+1 fires when speaker k's Turn lands), the
deterministic core. The precursor's concurrent chunked-cascade (all N stream at once, next
fires at a chunk boundary) is the pair_coding pattern; a conversation can adopt it later, but
turn-based keeps the CI record deterministic for Level-2 replay.

Stage 5 of the substrate refactor: `conversation_topology` returns a frozen typed `Topology`
declaration (design review r3 "Topology construction"), not a builder-function callback.
Names derive from the code or pin to the closed `_Vocab` / instrument-name enums where the name is
a contract on the record: speaker kinds derive as `speaker-<i>` (body `speaker` + per-copy key); the
transcript View pins to `transcript` (every speaker and instrument reads it); the round-robin
Triggers derive as `<next-speaker>-on-turn`; the `cg` / `repair` Route slots pin to the names the
speaker reads from `staged`. An instrument is a `Fragment` (one Producer, one `PerEvent` Trigger
pinned to the Producer's kind so `t.id == t.starts` holds for `web/app/derive/structure.ts`, and an
optional Route). The events are byte-identical to the pre-conversion builder's under a committed
derived-name map (only the derived names and `fingerprint.qualname` differ).
"""
```

New:

```python
"""Builds the turn-based conversation Topology that the four conversation examples configure."""
```

- The same file, lines 42–43 as they stand before the edit above. Old:

```python
from substrate.topology.registration import RegistrationError
from substrate.trigger import PerEvent
```

New:

```python
from substrate.exceptions import RegistrationError
from substrate.trigger import PerEvent
```

- The same file, lines 55–56 as they stand before the edits above. Old:

```python
from substrate.view.definition import View
from substrate._support.names import ViewName
```

New:

```python
from substrate.view.definition import View, ViewName
```

### Content assertions

- `sh -c "! grep -qE '_support|topology\.registration' src/substrate/examples/conversation/engine.py"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/conversation/engine.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/conversation/engine.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/conversation/engine.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/conversation/engine.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "examples/conversation/engine.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_conversation_declared.py tests/examples/conversation/test_conversation_demos.py tests/examples/conversation/test_instruments_grader.py` returns 0

## done criteria

The engine opens with one plain sentence and imports both names from the homes the form gives them.

## notes

The four examples are `debate.py`, `intel_asymmetry.py`, `natural_conversation.py` and `prisoners_dilemma.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
