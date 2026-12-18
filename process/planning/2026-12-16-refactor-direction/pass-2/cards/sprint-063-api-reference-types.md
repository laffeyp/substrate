# Sprint 063 — `docs/api.md` gives the new types of `completed` and `terminal_output`

---
id: 063
status: pending
phase: 2
pass_kind: docs
---

## scope

`docs/api.md` states the signatures cards 056 and 058 gave `terminal_output` and `completed`. The checkable property: each entry shows the type its function declares.

## prerequisites

- 056
- 058

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/api.md`, the entries `completed` and `terminal_output`
- `src/substrate/predicate/definition.py`
- `src/substrate/record/projections/summary.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the headings of `docs/api.md` still name exactly `substrate.__all__`

## artifact contract

### Files created

- none

### Files modified

- `docs/api.md`

### Edits

Lines 229–233, old:

````markdown
```python
completed(producer) -> Callable[[event], bool]
```

A Predicate over the raw event that is true when a Producer completes. It compares the `producer.kind` of a `substrate.ProducerCompleted` event with the kind derived for `producer`, so the author types no kind string.
````

New:

````markdown
```python
completed(producer) -> Callable[[TermContext], bool]
```

A condition over the `TermContext` that is true when a Producer completes. It compares the `producer.kind` of a `substrate.ProducerCompleted` event with the kind derived for `producer`, so the author types no kind string.
````

Line 440, old:

```python
terminal_output(record_root) -> Any
```

New:

```python
terminal_output(record_root) -> object
```

### Content assertions

- `grep -Fq "completed(producer) -> Callable[[TermContext], bool]" docs/api.md` returns 0
- `grep -Fq "terminal_output(record_root) -> object" docs/api.md` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/test_public_api.py` returns 0

## rules

- 16: the reference repeats what the code declares, so it changes when the code does.

## observation contract

Not required: `pass_kind: docs`.

## done criteria

Both entries match their functions, and the check returns 0.

## notes

`context` changes the entry `Join`, lines 217 to 223 of the same file. The two edits do not touch. The entry `resolve_blob_payload` at line 424 says `-> Any` and stays right while the function does.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
