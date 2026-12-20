---
id: 606
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 606 — the builders say what they are given

*Committed in substrate-ui.*

## scope

`validate_topology_inputs` in `backend/applications/builders.py` takes an `ApplicationSpec`. In `backend/applications/pair_coding.py` the table of the composites and the function it holds take a `SessionCatalog` and give two `SessionManifest`s.

## prerequisites

- 605 (the type of a spec)
- 411 (changes `builders.py`)

## context_files

- `../standards/python-form.md`, rule 16
- `../sdd-kit-3/AGENTS.md`
- `backend/applications/builders.py`, `backend/applications/pair_coding.py`, `backend/applications/catalog.py`
- `tests/orchestration/applications/test_builders.py`, `tests/test_pair_coding_composite_225c.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each application is built from the same inputs, with the same defaults.
- The first required input that is missing is the one named, in the same words.

## artifact contract

### Files created

- none

### Files modified

- `backend/applications/builders.py`, `backend/applications/pair_coding.py`

### Edits

1. **`backend/applications/builders.py`**. Old:

```python
from topologies.session.model_drivers.responders import Responders
```

New:

```python
from backend.applications.catalog import ApplicationSpec
from topologies.session.model_drivers.responders import Responders
```

Old:

```python
def validate_topology_inputs(spec: Any, inputs: dict[str, Any]) -> str | None:
    for field_name, field_spec in spec.inputs_schema.items():
        if not isinstance(field_spec, dict):
            continue
        if "default" in field_spec:
            continue
        if field_name not in inputs:
            return f"missing required input {field_name!r}"
    return None
```

New:

```python
def validate_topology_inputs(spec: ApplicationSpec, inputs: dict[str, Any]) -> str | None:
    for field_name, field_spec in spec.inputs_schema.items():
        is_required = isinstance(field_spec, dict) and "default" not in field_spec
        if is_required and field_name not in inputs:
            return f"missing required input {field_name!r}"
    return None
```

2. **`backend/applications/pair_coding.py`**. Old:

```python
    catalog: "SessionCatalog",
```

New:

```python
    catalog: SessionCatalog,
```

Old:

```python
) -> tuple["SessionManifest", "SessionManifest"]:
```

New:

```python
) -> tuple[SessionManifest, SessionManifest]:
```

Old:

```python
def build_pair_coding_sessions(catalog: Any, inputs: dict[str, Any]) -> tuple[Any, Any]:
```

New:

```python
def build_pair_coding_sessions(
    catalog: SessionCatalog, inputs: dict[str, Any]
) -> tuple[SessionManifest, SessionManifest]:
```

Old:

```python
COMPOSITE_APP_BUILDERS: dict[str, Callable[[Any, dict[str, Any]], tuple[Any, Any]]] = {
    "pair_coding": build_pair_coding_sessions,
}
```

New:

```python
COMPOSITE_APP_BUILDERS: dict[
    str, Callable[[SessionCatalog, dict[str, Any]], tuple[SessionManifest, SessionManifest]]
] = {
    "pair_coding": build_pair_coding_sessions,
}
```

3. `uv run --project . ruff format backend/applications/builders.py backend/applications/pair_coding.py`

### Content assertions

- `sh -c '! grep -nE "\"Session(Catalog|Manifest)\"|: Any[,)]|tuple\[Any" backend/applications/builders.py backend/applications/pair_coding.py'`

### Command exit codes

- `uv run --project . ruff check backend/applications` returns 0
- `uv run --project . ruff format --check backend/applications` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 backend/applications/builders.py backend/applications/pair_coding.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/applications/builders.py backend/applications/pair_coding.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/orchestration/applications tests/test_pair_coding_composite_225c.py tests/test_server_topology_run_225a.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_pair_coding_composite_225c.py` opens the two sessions through the route, and `test_builders.py` runs each topology to its end.

## rules

- 16: a known thing has its type, not `Any`.

## done criteria

`ANN401` finds nothing in the two files.

## notes

The inputs of a run stay `dict[str, Any]`. They are JSON a caller sends, each application has its own, and each builder turns every one into its type as it reads it.

`from __future__ import annotations` stands in `pair_coding.py`, so the two session types are read by mypy alone and stay under `TYPE_CHECKING`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two modules, one concept.
