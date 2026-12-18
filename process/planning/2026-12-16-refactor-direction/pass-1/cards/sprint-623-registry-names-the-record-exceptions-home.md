# Sprint 623 — the canonical home registry names `substrate/record/exceptions.py`

```yaml
---
id: 623
status: pending
phase: 1
pass_kind: docs
---
```

Kind: retarget (docs). Written against substrate `fbddbee4`. Row R-a of `DECK-chunk-2-record.md`. Card 467 also changes `process/WORKING_AGREEMENT.md`: it rewrites line 141 and adds one line after it. Card 584 also changes the file, at lines 134–264, and keeps its 414 lines. Neither touches line 88, the one this card changes.

## scope

In the canonical home registry of `process/WORKING_AGREEMENT.md`, line 88 (the row for `on_failure`), make the closing note name both exceptions modules: the root module for `describe_error` and the error types it keeps, `substrate/record/exceptions.py` for the run record's. The property to check: line 88 names `substrate/record/exceptions.py`, and the file's line count is unchanged.

## prerequisites

- 358 (after it, the record's error types live only in `src/substrate/record/exceptions.py`)
- 467 (only so that the line-count assertion below reads 414; this card does not touch line 141)
- 584 (changes other rows of the same file and keeps its length)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `process/WORKING_AGREEMENT.md` (413 lines at `fbddbee4`, 414 after card 467)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Only line 88 changes; no line is added or removed.

## artifact contract

### Files created

- none

### Files modified

- `process/WORKING_AGREEMENT.md`

### Steps

1. Replace line 88.

   Old:

```markdown
| `on_failure` (the failure path: a body's exception becomes one declared event, catching `Exception` only) | `substrate/producer.py` | Writes no state (B3). The error types and `describe_error` are in `substrate/exceptions.py`. |
```

   New:

```markdown
| `on_failure` (the failure path: a body's exception becomes one declared event, catching `Exception` only) | `substrate/producer.py` | Writes no state (B3). `describe_error` and the general error types are in `substrate/exceptions.py`; the thirteen the run record raises, `ReplayError` and `BusLockedError` among them, are in `substrate/record/exceptions.py`. |
```

### Content assertions

- `sed -n 88p process/WORKING_AGREEMENT.md | grep -qF 'are in `substrate/record/exceptions.py`. |'` returns 0.
- `sed -n 88p process/WORKING_AGREEMENT.md | grep -qF '| `on_failure` (the failure path'` returns 0.
- `test "$(wc -l < process/WORKING_AGREEMENT.md | tr -d ' ')" = 414` returns 0.
- `test -f src/substrate/record/exceptions.py` returns 0.
- Before the commit, with cards 467 and 584 already committed, `git diff --numstat -- process/WORKING_AGREEMENT.md` prints `1`, a tab, `1`, a tab, `process/WORKING_AGREEMENT.md`.

### Command exit codes

- `sh -c "test \"\$(grep -c 'substrate/record/exceptions.py' process/WORKING_AGREEMENT.md)\" = 1"` returns 0.

No `ruff`, `mypy` or `pytest` command: the card changes no Python file (chunk 1 deck, "Edited under direction 25").

## observation contract

- None needed: a registry row is documentation. No record changes by design.

## done criteria

The registry row for `on_failure` names both exceptions modules, and the command above returns 0.

## notes

- Row R-a of `DECK-chunk-2-record.md`; Settled R1 there decides which classes are the record's.
- The other registry row that names `substrate/exceptions.py` (line 125, `EmbeddedRunFailed`) stays true after 358: that class stays in the root module.
- `process/BLACKBOARD.md` is not written.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
