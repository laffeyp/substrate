---
id: 196
status: pending
phase: 1
pass_kind: docs
---

# Sprint 196 — the topology guide names the moved modules

## scope

`docs/adding-a-topology.md` points the reader at the files that defined the code review and coding flow topologies. It names `topology.py` instead, where cards 186 and 187 put them.

## prerequisites

- 186 (creates `src/substrate/topologies/code_review/topology.py`)
- 187 (creates `src/substrate/topologies/coding_flow/topology.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `docs/adding-a-topology.md`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the four paths change.

## artifact contract

### Files created

- none

### Files modified

- `docs/adding-a-topology.md`

### Edits

**`docs/adding-a-topology.md`**, line 3, the last sentence of the paragraph. Replace this text, which occurs once in the file:

```
`src/substrate/topologies/code_review/__init__.py` is a working template alongside.
```

with:

```
`src/substrate/topologies/code_review/topology.py` is a working template alongside.
```

**`docs/adding-a-topology.md`**, line 163. Replace this text, which occurs once in the file:

```
`code_review.py` is the fuller worked example
```

with:

```
`src/substrate/topologies/code_review/topology.py` is the fuller worked example
```

**`docs/adding-a-topology.md`**, line 179. Old:

```
- `src/substrate/topologies/code_review/__init__.py` — canonical template (roles, adjudication, cancellation).
```

New:

```
- `src/substrate/topologies/code_review/topology.py` — canonical template (roles, adjudication, cancellation).
```

**`docs/adding-a-topology.md`**, line 182. Old:

```
- `src/substrate/topologies/coding_flow/__init__.py` — a `Topology` composed from `best_of_n_fragment`.
```

New:

```
- `src/substrate/topologies/coding_flow/topology.py` — a `Topology` composed from `best_of_n_fragment`.
```

### Content assertions

- `sh -c '! grep -qE "(code_review|coding_flow)/__init__" docs/adding-a-topology.md'`
- `test "$(grep -o 'code_review/topology.py' docs/adding-a-topology.md | wc -l | tr -d ' ')" -eq 3`
- `sh -c 'test -f src/substrate/topologies/code_review/topology.py && test -f src/substrate/topologies/coding_flow/topology.py'`

### Command exit codes

- none beyond the assertions: the file is prose, and no test reads it

## observation contract

None; the card changes no behavior.

## done criteria

The guide names no file that has moved, and the assertions above exit 0.

## notes

Line 163 named `code_review.py`, which does not exist.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
