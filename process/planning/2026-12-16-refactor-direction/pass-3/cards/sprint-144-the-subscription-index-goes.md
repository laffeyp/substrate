---
id: 144
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 144 — the subscription index goes

## scope

`runtime/subscription_index.py` is removed with the test that names its path, `tests/runtime/test_subscription_index.py`. `bus/dispatch.py` and `tests/bus/test_dispatch.py` take their place.

## prerequisites

- 122 (creates `Dispatch` and its tests)
- 137, 139, 143 (remove the last importers)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `tests/runtime/test_subscription_index.py`
- `tests/bus/test_dispatch.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each case of the removed test is a case of `tests/bus/test_dispatch.py`.

## artifact contract

### Files created

- none

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Files removed

- `src/substrate/runtime/subscription_index.py`
- `tests/runtime/test_subscription_index.py`

### Edits

`git rm src/substrate/runtime/subscription_index.py tests/runtime/test_subscription_index.py`

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree, as card 143 leaves it. Old:

```
    run_result.py
    subscription_index.py
```

New:

```
    run_result.py
```

### Content assertions

- `sh -c '! git grep -nE "subscription_index|SubscriptionIndex" -- src tests research scripts'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/bus tests/test_structure.py tests/test_public_api.py` returns 0

## observation contract

None; the card removes code that does not run.

## rules

- 11: code nobody uses is deleted.

## done criteria

No file names the subscription index.

## notes

The test goes because it names a path the plan moves (C12): the index becomes the Bus's dispatch, which answers with parts and takes no `Subscription`. Its seven subscriptions are the seven parts of `test_dispatch.py`, in the same order. Its cases and their places there, where "case" means one of `test_an_event_reaches_each_part_that_listens_once_in_declared_order`:

| Case of the old file | Place |
| --- | --- |
| `test_index_matches_scan_across_event_shapes`: `Alpha`, `Beta`, `Gamma` and `Unsubscribed` without a Producer | cases 1 to 4 |
| the same test: `Alpha` from `worker`, instance `01INSTANCE` | case 5 |
| the same test: `Alpha` from `worker`, instance `01OTHER` | case 6 |
| the same test: `Beta` from `worker`, instance `01OTHER` | case 7 |
| the same test: `Gamma` from `idle`, instance `01INSTANCE` | case 8 |
| the same test: `Unsubscribed` from `idle`, instance `01OTHER` | case 9 |
| the same test: `Unsubscribed` from `worker`, instance `01INSTANCE` | case 10 |
| `test_index_returns_scan_order_on_the_card_shape`: `Alpha` gives positions 0, 1, 2, 5 | case 1, which names those four parts in that order |
| `test_subscriber_filed_under_two_buckets_appears_once`: `Alpha` from `worker`, where position 5 is found twice | case 6, which names `alpha-worker` once |
| `test_empty_index_and_no_match_return_empty`: an index of nothing | `test_no_parts_are_reached_when_there_are_none` |
| the same test: `Nope`, without a Producer and from an unknown one | cases 4 and 9 |

The test file is in the list of the group `callers`, which has nothing left to do for it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files go, one concept.
