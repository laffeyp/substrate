# Sprint 243 — finish `tests/kernel/test_subscription_index.py`

---
id: 243
status: pending
phase: 1
pass_kind: docs
---

## scope

`tests/kernel/test_subscription_index.py` opens with one sentence saying what it tests, with no card number.

## prerequisites

- none

## context_files

- `tests/kernel/test_subscription_index.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_subscription_index.py`

### Invariants

- No line below the module docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_subscription_index.py`

### Edits

Lines 3–14, old:

```python
"""The subscription dispatch index returns the scan's subscribers, in the scan's order (card 370).

The Bus built the per-event subscriber set by scanning every View / Route / Trigger and
calling `Subscription.matches` on each; card 370 replaces that with `SubscriptionIndex`,
built once per run and keyed by event kind and Producer id. This test pins the equivalence
the refactor rests on: for any event, `index.select(event)` is exactly the ordinals the scan
`[i for i, s in enumerate(subs) if s.matches(event)]` selects — same set, same order — so no
recorded frame can move. The reference topology carries a Trigger on several kinds and two
Views on one kind (the card's named case), plus producer-id and overlapping subscriptions, so
the multi-bucket merge and the dedup of a subscriber filed under more than one key are both
exercised.
"""
```

New:

```python
"""Tests that the subscription index selects the same subscribers, in the same order, as a scan."""
```

### Content assertions

- `grep -qxF '"""Tests that the subscription index selects the same subscribers, in the same order, as a scan."""' tests/kernel/test_subscription_index.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_subscription_index.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_subscription_index.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_subscription_index.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_subscription_index.py` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

The file opens with its sentence and its tests pass.

## notes

The history rule covers module docstrings; the test name on line 61 stays as it is.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
