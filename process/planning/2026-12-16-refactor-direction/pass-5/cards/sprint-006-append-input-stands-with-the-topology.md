---
id: 006
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 006 — `append_input` stands with the topology

## scope

`substrate.topology.at_rest` is in the import contracts beside the other modules of `topology/`, and the face of `substrate.topology` names `append_input`.

## prerequisites

- 005 (creates the module)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The core", "Package faces" and "Layers"
- `pyproject.toml`
- `src/substrate/topology/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No contract loses a module, and no ignore is added.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`
- `src/substrate/topology/__init__.py`

### Edits

Line numbers are those of the files at `de6c351f`. Each old text of `pyproject.toml` stands once in the file.

**`pyproject.toml`**, line 227, inside the row of the parts in the first contract. Old:

```
substrate.termination.terminator : substrate.topology.builder : 
```

New:

```
substrate.termination.terminator : substrate.topology.at_rest : substrate.topology.builder : 
```

**`pyproject.toml`**, lines 264–265, among the `source_modules` of the second contract. Old:

```toml
  "substrate.termination.terminator",
  "substrate.topology.builder",
```

New:

```toml
  "substrate.termination.terminator",
  "substrate.topology.at_rest",
  "substrate.topology.builder",
```

**`src/substrate/topology/__init__.py`**, lines 10–13. Old:

```python
from .topology import Fragment, Initial, Topology

__all__ = [
    "Topology",
```

New:

```python
from .topology import Fragment, Initial, Topology
from .at_rest import append_input

__all__ = [
    "append_input",
    "Topology",
```

### Content assertions

- `sh -c 'test "$(grep -o "substrate.topology.at_rest" pyproject.toml | wc -l)" -eq 2'`
- `uv run --locked --extra dev --python 3.12 python -c 'import substrate.topology as topology; assert "append_input" in topology.__all__; assert topology.append_input.__module__ == "substrate.topology.at_rest"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topology/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/topology/test_at_rest.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: the face names what code outside the package imports.
- 9: the module is held to the layer of the parts.

## done criteria

`lint-imports` reads the new module and passes.

## notes

The import stands last in the face because everything `at_rest.py` imports has been loaded by then.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
