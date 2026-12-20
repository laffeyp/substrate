---
id: 963
status: pending
phase: 5
pass_kind: functional
---

# Sprint 963 — the interrupt in a small topology has its Producer

*Committed in substrate-ui.*

## scope

`test_prompt_fragment_interrupt.py` sends its interrupt with `Runtime.start_producer(Initial(SESSION_INPUT, request))`, as the app does since card 448. Its topology holds `SESSION_INPUT` and passes no `external`. No test calls `inject_event`.

## prerequisites

- 443, 448 (the input Producer, and the app's interrupt through it)
- 507 (changes the fragment under test in its docstring alone)
- 951 (the place of the file)

## context_files

- `../standards/python-form.md`, rule 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Input from outside"
- `tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py`
- `topologies/session/session_inputs/input_producer.py`
- `topologies/session/prompt_assembly/interrupt_fragment.py`

## signal contract

### Emits

- none; a test only

### Consumes

- the files under `context_files`

### Invariants

- Both tests keep their names and what they check: one interrupt gives one fragment with its tier, its source, its precedence and its text; no interrupt gives none.

## artifact contract

### Files created

- none

### Files modified

- `tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py`

### Edits

1. The docstring. Old:

```python
"""interrupt fragment source — Phase 8 item 7 tests.

Verifies:
 - Injecting an InterruptRequested envelope onto a live session record fires
   the interrupt_fragment_producer, which emits exactly one PromptFragment
   (source="interrupt", precedence=95, provenance carries tier + source).
 - InterruptRequested lands on the record with producer=null (externally
   supplied via Runtime.inject_event).
 - When no interrupt is injected, no interrupt fragment appears — the
   producer is quiet by default.
"""
```

New:

```python
"""An interrupt sent into a live run gives the next prompt one fragment, and no interrupt gives none.

The interrupt comes from the session's input Producer, as the app sends it, into a topology that
holds that Producer, the fragment's Producer and one that keeps the run alive.
"""
```

2. The imports. Old:

```python
from topologies.session.prompt_assembly.interrupt_fragment import (
    interrupt_fragment_producer_factory,
)
```

New:

```python
from topologies.session.prompt_assembly.interrupt_fragment import (
    interrupt_fragment_producer_factory,
)
from topologies.session.session_inputs.input_producer import SESSION_INPUT
```

3. In `_minimal_interrupt_topology`. Old:

```python
        producers=(pulse, interrupt_fragment),
```

New:

```python
        producers=(pulse, interrupt_fragment, SESSION_INPUT),
```

This line goes:

```python
        external=(InterruptRequested,),
```

4. In the first test. Old:

```python
            runtime.inject_event(
                InterruptRequested(
                    session_id="s_test",
                    tier="soft",
                    source="test:injection",
                )
            )
```

New:

```python
            request = InterruptRequested(
                session_id="s_test", tier="soft", source="test:injection"
            )
            runtime.start_producer(Initial(SESSION_INPUT, request))
```

Old:

```python
    assert marks[0].get("producer") is None
```

New:

```python
    assert marks[0]["producer"]["kind"] == SESSION_INPUT.kind
```

5. `uv run --project . ruff format tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py`

### Content assertions

- `sh -c '! git grep -nE "inject_event|append_at_rest|external=" -- "tests/*.py"'`
- `test "$(grep -c '^def test_' tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py)" -eq 2`

### Command exit codes

- `uv run --project . ruff check tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py` returns 0
- `uv run --project . ruff format --check tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/topologies/session/prompt_assembly/test_prompt_fragment_interrupt.py -q -p no:cacheprovider` returns 0

## observation contract

The first test runs the topology, sends the interrupt after a tenth of a second and reads the fragment off the record.

## rules

- 12: `start_producer` and `SESSION_INPUT` exist.
- 21: the test sends the interrupt as the app sends it.

## done criteria

No test names a form of substrate that brings an event in without a Producer.

## notes

One assertion changes: the interrupt had no Producer, and has one now (the form, "Interrupts stop what they stop today"). Card 448 made the same change in the test of the whole session.

`SESSION_INPUT` declares five events, and the topology listens to one. A Topology may hold a Producer whose other events nothing hears.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
