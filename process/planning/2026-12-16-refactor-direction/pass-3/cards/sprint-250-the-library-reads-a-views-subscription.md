---
id: 250
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 250 — the library reads a View's subscription

## scope

In `../substrate-ui`, `vulture_whitelist.py` names `subscription`, the attribute of an old-form View that the library reads and that substrate-ui's dead-code check cannot see being read.

## prerequisites

- 249 (installs the substrate of this pass in that worktree)

## where this card runs

In `../substrate-ui`, on its branch `pass3-run2`, after card 238 and before card 239. `git status --short` prints nothing there before it begins. Every path and command below is from the root of `../substrate-ui`, unless it begins with `../`.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `vulture_whitelist.py`
- `scripts/check_dead_code.py`
- `../substrate/src/substrate/view/view.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `scripts/dead_code_baseline.json` does not change.

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/vulture_whitelist.py`

### Edits

**`../substrate-ui/vulture_whitelist.py`**, after `_.line_index_scans`. Old:

```python
_.deterministic

_.request_queue_size
```

New:

```python
_.deterministic

_.subscription

_.request_queue_size
```

### Content assertions

- `grep -qx "_.subscription" vulture_whitelist.py`

### Command exit codes

- `uv run --project . ruff check vulture_whitelist.py` returns 0
- `uv run --project . ruff format --check vulture_whitelist.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add vulture_whitelist.py
git commit -m "pass 3, card 250: the library reads a View's subscription"
```

## observation contract

None; the file is never imported or run.

## rules

- 12: the file is the one the check already has for a name the code reaches in ways it cannot see; `_.deterministic`, the other attribute of these Views, stands there for the same reason.

## done criteria

The dead-code check passes, and still passes when `scripts/gen_kinds.py` no longer reads `subscription`.

## notes

`BoomView` in `gen_demo_records.py:101` and the old-form Views in `topologies/session/views/projections.py` set `subscription`. The library reads it in `view/view.py`, through the state an old-form View makes. Until card 239, `scripts/gen_kinds.py` read an attribute of that name too, and that hid it from the check. These Views keep the old form until pass 5, which takes the line out with them.

This card was written when card 239 stopped in the build (E5): its edits were refused by the commit hook with `gen_demo_records.py:101 unused variable subscription (not in baseline)` and `topologies/session/views/projections.py:236 unused attribute subscription (not in baseline)`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
