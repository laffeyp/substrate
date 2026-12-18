---
id: 094
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 094 — two ready-made topologies call Join.ready and Join.group

## scope

`topologies/best_of_n/topology.py` and `topologies/code_review/topology.py` call `ready` and `group` where they called `ready_in` and `group_in`.

## prerequisites

- 092 (lets `ready` and `group` take a `Ctx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §4
- `src/substrate/topology/join.py`
- `src/substrate/topologies/best_of_n/topology.py`
- `src/substrate/topologies/code_review/topology.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The ids of the two Triggers do not change; both have their names pinned.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/best_of_n/topology.py`
- `src/substrate/topologies/code_review/topology.py`

### Edits

**`src/substrate/topologies/best_of_n/topology.py`**, lines 139–143. Old:

```python
        when=round_done.ready_in,
        input=lambda c: {
            "round": c.event.round,
            "verdicts": round_done.group_in(c),
        },
```

New:

```python
        when=round_done.ready,
        input=lambda c: {
            "round": c.event.round,
            "verdicts": round_done.group(c),
        },
```

**`src/substrate/topologies/code_review/topology.py`**, lines 142–143. Old:

```python
        when=critiques_in.ready_in,
        input=lambda c: {"critiques": critiques_in.group_in(c)},
```

New:

```python
        when=critiques_in.ready,
        input=lambda c: {"critiques": critiques_in.group(c)},
```

### Content assertions

- `sh -c '! git grep -nE "ready_in|group_in" -- src/substrate ":!src/substrate/topology/join.py"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/best_of_n/topology.py src/substrate/topologies/code_review/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/best_of_n/topology.py src/substrate/topologies/code_review/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topologies/best_of_n tests/topologies/code_review` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 17: one act has one name, `round_done.ready` and `round_done.group`.

## done criteria

Only `topology/join.py` names `ready_in` and `group_in`.

## notes

The assertion needs card 093 built, as the order in the deck has it. `ANN401` is not checked on these files: the form ignores `topologies` by tree.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
