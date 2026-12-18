---
id: 095
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 095 — Join has one pair of methods

## scope

`group_in` and `ready_in` go from `topology/join.py`, which ends the parallel change card 092 began, and `docs/api.md` describes the two methods that remain.

## prerequisites

- 093, 094 (move every caller)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §4 and gate 1
- `src/substrate/topology/join.py`
- `docs/api.md`, lines 215–225

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The headings of `docs/api.md` still name exactly `substrate.__all__`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/join.py`
- `docs/api.md`

### Edits

**`src/substrate/topology/join.py`**, the end of the file as card 092 leaves it. Old:

```python
    def _key_of(self, payload: object) -> Hashable:
        return self.key(payload if isinstance(payload, Mapping) else msgspec.to_builtins(payload))

    def group_in(self, context: Ctx[Any]) -> list[Any]:
        return self.group(context)

    def ready_in(self, context: Ctx[Any]) -> bool:
        return self.ready(context)
```

New:

```python
    def _key_of(self, payload: object) -> Hashable:
        return self.key(payload if isinstance(payload, Mapping) else msgspec.to_builtins(payload))
```

**`docs/api.md`**, line 223. Old:

```
A named fan-in: a group is ready when `count` events of type `on` have arrived in `view`. `key` groups the payloads; left out, the whole View is one group. `.ready` and `.group` serve a raw trigger context, `.ready_in` and `.group_in` the typed `Ctx`. A Join is a View plus a Predicate over public interfaces and adds no kernel primitive.
```

New:

```
A named fan-in: a group is ready when `count` events of type `on` have arrived in `view`. `key` groups the payloads; left out, the whole View is one group. Both methods take the `Ctx` a Trigger's callbacks receive: `.ready(c)` answers whether the group of the event that fired has reached `count`, and `.group(c)` gives that group's events in the View's order. A Join is a View plus a Predicate over public interfaces and adds no kernel primitive.
```

### Content assertions

- `sh -c '! git grep -nE "ready_in|group_in" -- src tests research scripts docs'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/join.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/topology/join.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/join.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_joins.py tests/test_public_api.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the second pair of methods has no user, so it is deleted.

## done criteria

Gate 1 of the form holds for `group_in` and `ready_in`, and `join.py` is finished.

## notes

Card 063 of `readers` changes lines 229–233 and 440 of `docs/api.md`; this card changes line 223 only. substrate-ui names neither method: `git grep -nP '(group|ready)_in'` over its Python files finds nothing.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
