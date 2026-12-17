# Sprint 030 — the runtime package states its parts

```yaml
---
id: 030
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (the package's statement of its parts). Written against substrate `2f3fb7fc` as sprint 011 leaves it.

## scope

Give `src/substrate/runtime/__init__.py` the imports and the `__all__` it lacks: the ten public names the package holds, imported for the type checker and resolved on first use at run time. The Architect's NOTE in the file stays. The property to check: `substrate.runtime.__all__` lists the ten names, each resolves to the object `substrate` exports under that name, and `import substrate.runtime` loads no submodule.

## prerequisites

- 011 (`src/substrate/runtime/exceptions.py` exists)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/runtime/__init__.py` (7 lines)
- `src/substrate/trigger/__init__.py` (53 lines) — the same construction, already in the tree

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–7 of `runtime/__init__.py` stay as they are: the licence, the docstring, and NOTE 19 (lines 6–7, `# NOTE: Why is every init empty....`).
- The module imports no submodule of `substrate.runtime` when it is first imported. `src/substrate/bus.py` imports `runtime.trigger_firing`, `runtime.payload_resolution` and `runtime.subscription_index`, and `runtime/execution.py` imports `bus`; an `__init__.py` that imported `.execution` at once would fail whenever `bus` is imported before `runtime`.
- No use of `importlib.import_module` or `__import__` (`scripts/check_string_loads.sh` allows them only under `cli/`).
- No other file changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/__init__.py`

### Steps

1. After line 7 of `src/substrate/runtime/__init__.py`, add one blank line and then exactly this:

```python
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .exceptions import RecordNotAtRestError as RecordNotAtRestError
    from .execution import Runtime as Runtime
    from .external_event import (
        ExternalEvent as ExternalEvent,
        append_at_rest as append_at_rest,
    )
    from .lifecycle_events import (
        ProducerCancelled as ProducerCancelled,
        ProducerCompleted as ProducerCompleted,
        ProducerFailed as ProducerFailed,
        RunStarted as RunStarted,
    )
    from .run_result import (
        RunResult as RunResult,
        current_record_root as current_record_root,
    )

__all__ = [
    "Runtime",
    "RunResult",
    "current_record_root",
    "ExternalEvent",
    "append_at_rest",
    "RecordNotAtRestError",
    "RunStarted",
    "ProducerCompleted",
    "ProducerFailed",
    "ProducerCancelled",
]


def __getattr__(name: str) -> Any:
    if name not in __all__:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value: Any
    if name == "Runtime":
        from . import execution

        value = execution.Runtime
    elif name in ("RunResult", "current_record_root"):
        from . import run_result

        value = getattr(run_result, name)
    elif name in ("ExternalEvent", "append_at_rest"):
        from . import external_event

        value = getattr(external_event, name)
    elif name == "RecordNotAtRestError":
        from . import exceptions

        value = exceptions.RecordNotAtRestError
    else:
        from . import lifecycle_events

        value = getattr(lifecycle_events, name)
    globals()[name] = value
    return value
```

2. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/runtime/__init__.py`.

### Content assertions

- `grep -c '^# NOTE: Why is every init empty' src/substrate/runtime/__init__.py` prints `1`.
- `grep -c '^__all__ = \[$' src/substrate/runtime/__init__.py` prints `1`.
- `sh -c "! grep -qE 'import_module|__import__' src/substrate/runtime/__init__.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.runtime as r; assert len(r.__all__) == 10; assert all(getattr(r, n) is getattr(substrate, n) for n in r.__all__)"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import sys, types, pathlib; p = types.ModuleType('substrate'); p.__path__ = [str(pathlib.Path('src/substrate').resolve())]; sys.modules['substrate'] = p; import substrate.runtime; assert not [m for m in sys.modules if m.startswith('substrate.runtime.')]; import substrate.bus; from substrate.runtime import Runtime; assert Runtime.__name__ == 'Runtime'"` returns 0. (A bare `substrate` package, so `substrate/__init__.py` does not run: the package loads nothing on import, `bus` imports before `runtime.execution`, and `Runtime` still resolves.)
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.runtime as r
try:
    r.no_such_name
except AttributeError:
    pass
else:
    raise SystemExit(1)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_runtime.py tests/kernel/test_lifecycle_structs.py tests/kernel/test_typed_topology.py tests/test_public_api.py -q`

The project-wide `scripts/check_string_loads.sh` runs at chunk close; the content assertion above searches this file for `import_module` and `__import__`.

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`runtime/__init__.py` holds an import and an `__all__` of ten names under its docstring and NOTE 19, resolves each name on first use, and every command above returns 0.

## notes

- Inventory instance E3; plan comment 19. The construction is PEP 562 (module `__getattr__`), as `src/substrate/trigger/__init__.py:37-53` uses it (deck, Settled 7).
- `tests/kernel/test_lifecycle_structs.py:19` reads `from substrate.runtime import lifecycle_events`. `lifecycle_events` is not in `__all__`, so `__getattr__` raises `AttributeError` for it and the import system then loads the submodule, as it does today.
- NOTE 19 stays; the plan removes a NOTE in the card that carries it out, and the pass-1 gate for comment 19 covers every `__init__.py` of the library, most of them in chunk 2.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
