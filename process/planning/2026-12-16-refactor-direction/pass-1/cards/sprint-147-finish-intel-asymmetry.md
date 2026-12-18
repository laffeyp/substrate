# Sprint 147 — `intel_asymmetry.py` opens with one plain sentence

---
id: 147
status: pending
phase: 1
pass_kind: architecture
---

## scope

Replace the module docstring of `src/substrate/examples/intel_asymmetry.py`, which cites `F-OBS-2` and `F-BUS-6` and names the missing file `../conversation.py`, with one plain sentence. The property to check: the structure test passes on the module.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/intel_asymmetry.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- Only the docstring changes; the example's committed run record does not.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/intel_asymmetry.py`, lines 3–12. Old:

```python
"""intel_asymmetry — INFORMATION asymmetry: each analyst holds private intel, must reach a joint
call.

A thin config over the conversation engine (`../conversation.py`). The deciding analyst structures
ITS OWN turn into a typed `JointCall` (its current calibrated assessment) and emits it at its own
mouth (`outcome=`) — provenance is the analyst, not a downstream parser (F-OBS-2), and the bus
validates it (F-BUS-6). `_intel_outcome` prefers the prompt-mandated 'ASSESSMENT: x CONFIDENCE: n%'
line and returns None when the analyst made no call (honest absence). CI menus supply deterministic
decision-bearing lines. Record in `records/`.
"""
```

New:

```python
"""Two analysts who hold different intelligence each give a call over the conversation engine."""
```

### Content assertions

- `sh -c "! grep -qE 'F-(OBS|BUS)-|conversation\.py' src/substrate/examples/intel_asymmetry.py"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/intel_asymmetry.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/intel_asymmetry.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/intel_asymmetry.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/intel_asymmetry.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "examples/intel_asymmetry.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_conversation_demos.py` returns 0

## done criteria

The module opens with one plain sentence and the example runs as before.

## notes

Each analyst's turn yields its own `JointCall`, hence "each give a call".

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
