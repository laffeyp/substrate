# Sprint 216 — the runtime-liveness and to-registration tests open with one plain sentence

```yaml
---
id: 216
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 090 changes import lines of `tests/kernel/test_runtime_liveness.py` (one import becomes two, so the file is 173 lines) and card 091 changes import lines of `tests/kernel/test_to_registration.py` (55 lines kept); neither touches lines 1–12 or 1–8, which are as quoted below.

## scope

Replace the module docstrings of `tests/kernel/test_runtime_liveness.py` (which cites kernel sprint 251 and audit findings F016–F037) and `tests/kernel/test_to_registration.py` (which cites sprint 464) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their eight tests.

## prerequisites

- 090 (`test_runtime_liveness.py` is 173 lines after it; lines 3–12 are as quoted in step 1)
- 091 (`test_to_registration.py` stays 55 lines; lines 3–8 are as quoted in step 2)
- Deck order: after 215.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_runtime_liveness.py` (173 lines after 090)
- `tests/kernel/test_to_registration.py` (55 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; no import, test or helper changes. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_runtime_liveness.py`
- `tests/kernel/test_to_registration.py`

### Steps

1. In `tests/kernel/test_runtime_liveness.py`, replace lines 3–12.

   Old:

```python
"""Kernel sprint 251: runtime liveness and one copy of each rule.

Each test is one lens-audit finding:
- F016: `cancel_producer` returns the instance's real parent, not None;
- F018: a relative and an absolute spelling of one record root find the same live runtime;
- F024: `Budget.event_counts` stops a Producer at its cap (it was stored and only warned about);
- F028: a factory that raises when built is refused at registration, not swallowed;
- F037: one subscription rule, on `Subscription.matches`;
- F022, F033: one copy of the run-outcome and run-failure strings.
"""
```

   New:

```python
"""Tests cancellation, event-count caps, factory refusal, subscription matching and run outcomes."""
```

   The file is then 164 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `tests/kernel/test_to_registration.py`, replace lines 3–8.

   Old:

```python
"""Sprint 464 — `Topology.to_registration()` is what the Runtime drives from.

Declaration checks that outlive the one-time equivalence proof: a Producer with `state=` hands back
one body per run from its `Registration`, and an `Embedded` Producer's export map reaches the
`Registration` in wire form.
"""
```

   New:

```python
"""Tests that `Topology.to_registration()` carries per-run Producer bodies and an export map."""
```

   The file is then 50 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p tests/kernel/test_runtime_liveness.py` prints `"""Tests cancellation, event-count caps, factory refusal, subscription matching and run outcomes."""`.
- `sed -n 3p tests/kernel/test_to_registration.py` prints `"""Tests that `Topology.to_registration()` carries per-run Producer bodies and an export map."""`.
- `test "$(wc -l < tests/kernel/test_runtime_liveness.py)" -eq 164 && test "$(wc -l < tests/kernel/test_to_registration.py)" -eq 50` returns 0.
- `sh -c "! grep -qiE 'sprint|F0[0-9][0-9]|lens-audit' tests/kernel/test_runtime_liveness.py tests/kernel/test_to_registration.py"` returns 0.
- `head -1 tests/kernel/test_runtime_liveness.py tests/kernel/test_to_registration.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_runtime_liveness.py tests/kernel/test_to_registration.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_runtime_liveness.py tests/kernel/test_to_registration.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_runtime_liveness.py tests/kernel/test_to_registration.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `8 passed` (6 and 2), as at `76feb96b`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 125 and 126 of the list in `DECK-chunk-1.md`. The sentence says what the file tests when pass 1 ends (deck Settled 9); the sprint numbers and audit-finding ids go.
- The old docstring of `test_runtime_liveness.py` lists F018 (one record root spelled two ways); the file has no test for it at `76feb96b`, and the new sentence names only what the six tests check (cancellation, `event_counts` caps, a raising factory, `Subscription.matches`, the outcome strings; `test_quiescence_takes_no_timer` checks the run-outcome policy).
- `W505` holds docstrings to 100 columns; the new lines are 100 and 96 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
