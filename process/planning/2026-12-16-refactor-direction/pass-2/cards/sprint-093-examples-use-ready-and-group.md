---
id: 093
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 093 — two examples call Join.ready and Join.group

## scope

`examples/code_evolution.py` and `examples/research_sweep.py` call `ready` and `group` where they called `ready_in` and `group_in`.

## prerequisites

- 092 (lets `ready` and `group` take a `Ctx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §4
- `src/substrate/topology/join.py`
- `src/substrate/trigger/definition.py`, lines 107–131
- `src/substrate/examples/code_evolution.py`, lines 240–275
- `src/substrate/examples/research_sweep.py`, lines 186–231

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The ids of the two Triggers do not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/code_evolution.py`
- `src/substrate/examples/research_sweep.py`

### Edits

**`src/substrate/examples/code_evolution.py`**, line 258. Old:

```python
                when=lambda c: generation_done.ready_in(c),
```

New:

```python
                when=lambda c: generation_done.ready(c),
```

**`src/substrate/examples/research_sweep.py`**, lines 204–205. Old:

```python
        when=findings_in.ready_in,
        input=lambda c: {"findings": findings_in.group_in(c)},
```

New:

```python
        when=findings_in.ready,
        input=lambda c: {"findings": findings_in.group(c)},
```

### Content assertions

- `sh -c '! grep -n "ready_in\|group_in" src/substrate/examples/code_evolution.py src/substrate/examples/research_sweep.py'`
- `grep -q "when=lambda c: generation_done.ready(c)," src/substrate/examples/code_evolution.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/code_evolution.py src/substrate/examples/research_sweep.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/code_evolution.py src/substrate/examples/research_sweep.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/code_evolution tests/examples/test_code_evolution.py tests/examples/test_code_evolution_declared.py tests/test_installed_public_examples.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 17: one act has one name, `findings_in.ready` and `findings_in.group`.

## done criteria

Neither file names `ready_in` or `group_in`.

## notes

The lambda in `code_evolution.py` stays. That Trigger has no `name`, so its id comes from `when.__name__` (`trigger/definition.py`, `Trigger.id`); a lambda adds nothing to it, and the bound method `generation_done.ready` would add `-ready`. The Trigger in `research_sweep.py` has its name pinned, `name=_Vocab.CRITIQUE`.

`ANN401` is not checked on these files: the form ignores `examples` by tree.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
