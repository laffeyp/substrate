---
id: 245
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 245 — the public API drops the `Registration`

## scope

`substrate/__init__.py` no longer exports `Registration`, and `docs/api.md` loses its section and the words on `to_registration()` and `describe(registration)`.

## prerequisites

- 078, 158 (change both files)
- 244 (leaves nothing that returns a `Registration`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/__init__.py`
- `docs/api.md`
- `tests/test_public_api.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `substrate.__all__` loses no other name.
- `tests/test_public_api.py` holds: the headings of `docs/api.md` and `substrate.__all__` name the same API.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/__init__.py`
- `docs/api.md`

### Edits

**`src/substrate/__init__.py`**, the import, as card 078 leaves it. Old:

```python
from .producer.producer import Budget, Cap, Producer
from .topology.registration import Registration
from .route import Route, Slot
```

New:

```python
from .producer.producer import Budget, Cap, Producer
from .route import Route, Slot
```

**`src/substrate/__init__.py`**, line 125 at `c29702a5`, in `__all__`. Old:

```python
    "Registration",
```

New:

```python
```

**`docs/api.md`**, the last paragraph of the section of the Topology, as card 158 leaves it. Old:

```
Deprecated: `external`, for which `input_producer` declares a Producer; `as_fragment()`, for which `includes` takes the Topology itself; `to_registration()` and `describe(registration)`, for which a Topology's own parts and `manifest(bodies_for_run())` serve.
```

New:

```
`bodies_for_run()` gives the body of each Producer by its kind, and `manifest(bodies)` the `TopologyManifest` that a run records in `RunStarted`. A test reads the parts themselves: `topology.producers`, `topology.triggers` and the rest, and fires a Trigger with its own `when` and `input`.

Deprecated: `external`, for which `input_producer` declares a Producer; `as_fragment()`, for which `includes` takes the Topology itself.
```

**`docs/api.md`**, the section of the Registration, as card 158 leaves it. Old:

````
### `Registration`

```python
Topology.to_registration() -> Registration
```

Deprecated: read the parts of the Topology. A second form of a Topology that no run reads: `producer_kinds` and `views` by name, `triggers`, `routes` and `initials` in order, `termination`, `baseline`, `external_kinds` and whether any Trigger has a wall-clock cooldown.

### `Producer`
````

New:

````
### `Producer`
````

### Content assertions

- `sh -c '! grep -nE "to_registration|\bRegistration\b" src/substrate/__init__.py docs/api.md'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate; raise SystemExit(hasattr(substrate, 'Registration') or 'RegistrationError' not in substrate.__all__)"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_public_api.py tests/test_guides_import.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: the package states its public names.
- 11: a form nobody uses is not offered.

## done criteria

The public API has no `Registration`.

## notes

The two files change in one card because `tests/test_public_api.py` compares them.

In the second edit the new text is empty: the line `    "Registration",` is removed from the list and nothing takes its place.

The plan removes the `Registration` in pass 3 and not by parallel change: its table of internal concepts says "Removed", where the table of public forms says "marked deprecated, removed in pass 6". Every caller in both repositories has moved.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
