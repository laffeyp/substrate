# Sprint 051 — `Producer`, its shapes and `on_failure` move into `producer/__init__.py`

```yaml
---
id: 051
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `93d58d4c` as sprints 007, 013, 015, 018 and 042 leave it.

## scope

Move the code of `src/substrate/producer/definition.py` (`Body`, `ContextBody`, `Producer`, `ProducerShape`, `ProducerFactory`, `EmbeddedShape`, `on_failure`, and the Architect's NOTE above `on_failure`) into `src/substrate/producer/__init__.py`, and leave `producer/definition.py` as a module that re-exports the seven names. The property to check: each of the seven names is one object whether read from `substrate.producer.definition` or from `substrate.producer`, and `producer/definition.py` defines no class and no function.

## prerequisites

- 007, 013, 018, 042 (`producer/definition.py` holds the shapes, `on_failure` under NOTE 14, the imports from `..names` and `..event`, and its one-line description)
- 015 (`producer/__init__.py` lists four names; the list is carried over)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/producer/definition.py`
- `src/substrate/producer/__init__.py` (6 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- NOTE 14 is carried unchanged: three comment lines, the first starting `# NOTE: Seems like an odd way to handle error handling.`, above `def on_failure(`.
- `substrate.producer.__all__` stays `["Producer", "Body", "ContextBody", "on_failure"]`.
- `producer/__init__.py` does not import `substrate.producer.embedded` or `substrate.embedded`: that code imports `substrate.runtime.execution`, and the import contract forbids the core modules any chain that reaches it.
- `producer/failure.py` and `producer/embedded.py` are not changed.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/producer/definition.py` (created again in step 3, after step 1 moves the old one)

### Files modified

- `src/substrate/producer/__init__.py`

### Steps

1. `git mv -f src/substrate/producer/definition.py src/substrate/producer/__init__.py`. The six-line `__init__.py` is replaced; the moved file's history follows it. Every import in it keeps its dots: the file stays in the same folder.
2. At the end of `src/substrate/producer/__init__.py`, after the line `    return wrapped`, add two blank lines and:

```python
__all__ = ["Producer", "Body", "ContextBody", "on_failure"]
```

   Line 3, the description `"""Producer and the body it is declared from, the shapes the runtime drives, and on_failure."""`, stays as it is.
3. Create `src/substrate/producer/definition.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports Producer, its shapes and `on_failure` at their old path until the last importer has
moved."""

from . import (
    Body,
    ContextBody,
    EmbeddedShape,
    Producer,
    ProducerFactory,
    ProducerShape,
    on_failure,
)

__all__ = [
    "Body",
    "ContextBody",
    "EmbeddedShape",
    "Producer",
    "ProducerFactory",
    "ProducerShape",
    "on_failure",
]
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/producer/__init__.py src/substrate/producer/definition.py`.

### Content assertions

- `grep -c '^class Producer\[In, Out\]:$' src/substrate/producer/__init__.py` prints `1`.
- `grep -c '^class ProducerShape(Protocol):$' src/substrate/producer/__init__.py` prints `1`.
- `grep -c '^def on_failure($' src/substrate/producer/__init__.py` prints `1`.
- `grep -c '^# NOTE: Seems like an odd way to handle error handling' src/substrate/producer/__init__.py` prints `1`.
- `grep -c 'Here a file named failure.py is a bit of a mislead' src/substrate/producer/__init__.py` prints `1`.
- `sh -c "! grep -q 'embedded' src/substrate/producer/__init__.py"` returns 0.
- `sh -c "! grep -qE '^(class|def) |NOTE' src/substrate/producer/definition.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.producer as p, substrate.producer.definition as d, substrate.producer.failure as f; assert len(d.__all__) == 7 and all(getattr(d, n) is getattr(p, n) for n in d.__all__); assert p.__all__ == ['Producer', 'Body', 'ContextBody', 'on_failure']; assert p.Producer is substrate.Producer and f.on_failure is p.on_failure is substrate.on_failure"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import sys, types, pathlib; p = types.ModuleType('substrate'); p.__path__ = [str(pathlib.Path('src/substrate').resolve())]; sys.modules['substrate'] = p; import substrate.producer; assert not [m for m in sys.modules if m.startswith(('substrate.runtime', 'substrate.embedded', 'substrate.producer.'))]"` returns 0. (Under a bare `substrate` package the Producer package loads no submodule of its own, no runtime and no embedded-run code.)

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/record tests/test_public_api.py -q`
- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design; a Producer's derived kind comes from the same `kebab`.

## done criteria

`producer/__init__.py` defines Producer, its shapes and `on_failure` under NOTE 14 and its one-line description, `producer/definition.py` re-exports the seven names, and every command above returns 0.

## notes

- Inventory instances P5 and D33 (the description `producer/__init__.py` lacked; the moved file brings the sentence sprint 042 wrote), and NOTE 14, which goes with `on_failure`.
- `producer/failure.py` reads `from .definition import on_failure`; it resolves through the new re-export until sprint 115 removes that file. `tests/kernel/test_declaration_state_shared.py:22` reads `from substrate.producer import definition as _prod` and uses `_prod.Body` and `_prod.Producer`; both are in the re-export.
- The files outside the chunk that import `substrate.producer.definition` (inventory, search S8; `git grep -nE 'producer\.definition|producer import definition' -- src tests scripts research` lists them) keep working through the re-export and move in sprints 054–108.
- `ProducerShape`, `ProducerFactory` and `EmbeddedShape` are not added to `__all__`: the list is the package's public names (sprint 015), and plan pass 3 removes the shapes. A name a module defines itself is importable without being listed.
- `substrate.producer.definition` stays a member of the bottom layer of the import contract; it now imports `substrate.producer`, which imports `substrate.names` and `substrate.event` at run time and `substrate.topology.registration` for the type checker only.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
