# Sprint 164 — `repair.py` says what it does and drops an unused constant

---
id: 164
status: pending
phase: 1
pass_kind: architecture
---

## scope

In `src/substrate/examples/conversation/instruments/repair.py`, replace the docstring, which describes a scan the code does not make, with one true sentence, and delete `REPAIR_CONTRADICTION`, which nothing uses. The property to check: `git grep REPAIR_CONTRADICTION` finds nothing under `src`, `tests`, `research` or `scripts`.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/conversation/instruments/repair.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `REPAIR_OK`, `REPAIR_MISALIGNED`, `Repair` and `repair_factory` stay as they are.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/conversation/instruments/repair.py`, lines 3–11. Old:

```python
"""Repair instrument — other-initiated repair as an emergence move.

Conversation analysis (Schegloff) names other-initiated repair: an interlocutor flags that the
prior turn needs clarification before the conversation continues. Stateless LLMs have no native
repair signal. This instrument supplies it: a side Producer fired on each Turn scans the
transcript for misalignment and emits a typed Repair event; on a non-ok status a Route prepends
a requires-repair cue to the next speaker's input. Repair dynamics EMERGE from the detector
firing, not from a prescription in a speaker's system prompt. Non-load-bearing (soft-fail).
"""
```

New:

```python
"""Emits a Repair whose status alternates by round or is the one the caller gives."""
```

- The same file, lines 24–26 as they stand before the edit above. Old:

```python
REPAIR_OK = "ok"
REPAIR_MISALIGNED = "misaligned"
REPAIR_CONTRADICTION = "contradiction"
```

New:

```python
REPAIR_OK = "ok"
REPAIR_MISALIGNED = "misaligned"
```

### Content assertions

- `sh -c "! git grep -q REPAIR_CONTRADICTION -- src tests research scripts"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/conversation/instruments/repair.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/conversation/instruments/repair.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/conversation/instruments/repair.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/conversation/instruments/repair.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "instruments/repair.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_natural_conversation_ablation.py tests/examples/conversation/test_conversation_engine.py` returns 0

## done criteria

The module opens with a sentence its code bears out, and holds no constant that nothing uses.

## notes

- `repair.py:40` discards the model's reply. Line 41 sets the status: with `alternate`, `misaligned` on even rounds and `ok` on odd ones; without it, `ci_status`.
- `git grep REPAIR_CONTRADICTION` in both repositories finds only its definition (rule 11: code nobody uses is deleted).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
