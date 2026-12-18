# Sprint 309 — the testing_support package states its parts

```yaml
---
id: 309
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (the package's statement of its parts). Written against substrate `fbddbee4`. No card before this one changes `src/substrate/testing_support/__init__.py`.

## scope

Give `src/substrate/testing_support/__init__.py`, which today holds only the two licence-header lines, a one-sentence description, the public names of the package's twelve modules imported for the type checker, an `__all__` of those 42 names, and a module `__getattr__` that resolves each name from its module on first use. The property to check: `substrate.testing_support.__all__` lists the 42 names, each resolves to the object its module defines, and `import substrate.testing_support` loads none of its submodules (so it never imports `pytest`, which `runtime_faults.py` needs and which only the `dev` extra installs).

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/testing_support/__init__.py` (2 lines)
- `src/substrate/runtime/__init__.py` (68 lines) — the same construction, already in the tree (deck chunk 1, Settled 7)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2 of `__init__.py`, the licence header, stay as they are. The file has no NOTE comment.
- `import substrate.testing_support` imports no submodule of the package. `runtime_faults.py:8` imports `pytest`, and substrate-ui's `substrate_boundary.py:52` imports `substrate.testing_support.assertions` outside its tests.
- No use of `importlib.import_module` or `__import__` (`scripts/check_string_loads.sh` allows them only under `cli/`).
- `from substrate.testing_support import runtime_faults` (used by `tests/kernel/test_cancel_before_start.py:22`, `tests/kernel/test_hold_resumed_run_start.py:12` and substrate-ui `tests/orchestration/inputs/test_cancel_wait.py:26`) keeps working: a module name is not in `__all__`, so `__getattr__` raises `AttributeError` for it and the import system loads the submodule.
- No other file changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/testing_support/__init__.py`

### Steps

1. After line 2 of `src/substrate/testing_support/__init__.py` (`# Copyright (C) 2026 Peter Laffey`), add exactly this, so that the file is 167 lines:

```python
"""Test helpers substrate ships: record assertions, tool doubles, harness streams and faults."""

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .assertions import (
        assert_event as assert_event,
        assert_no_event as assert_no_event,
        assert_sequence as assert_sequence,
        frame as frame,
        normalize as normalize,
        pin_frames as pin_frames,
    )
    from .background_task_start import start_background_task as start_background_task
    from .calculator import (
        CALCULATOR as CALCULATOR,
        TOOL_NAME_ADD as TOOL_NAME_ADD,
        TOOL_NAME_MUL as TOOL_NAME_MUL,
        Add as Add,
        Mul as Mul,
    )
    from .claude_harness_lines import (
        CLAUDE_LINES as CLAUDE_LINES,
        FINAL as FINAL,
        INTERIM as INTERIM,
        THINKING as THINKING,
        assistant_line as assistant_line,
    )
    from .claude_token_texts import CODE as CODE, PROSE as PROSE, SEED as SEED
    from .exception_repr_sites import sites_writing_a_repr as sites_writing_a_repr
    from .harness_stream_replay import (
        FIXTURES as FIXTURES,
        REPLAY as REPLAY,
        replaying as replaying,
    )
    from .responders import (
        arespond_respond_to as arespond_respond_to,
        channel_respond_to as channel_respond_to,
        plain_respond_to as plain_respond_to,
    )
    from .runtime_faults import (
        cancel_on_creation as cancel_on_creation,
        hold_resumed_run_start as hold_resumed_run_start,
    )
    from .time_budget import NO_BUDGET_US as NO_BUDGET_US, run_as_recorded as run_as_recorded
    from .tool_argument_tables import pair as pair, table_rows as table_rows
    from .tool_arguments import (
        assert_schema_matches_literal as assert_schema_matches_literal,
        at_root as at_root,
        cancel_ctx as cancel_ctx,
        golden_tool_schema as golden_tool_schema,
        mask_root as mask_root,
        observe as observe,
        outcome as outcome,
        positional as positional,
        run_decoded as run_decoded,
    )

__all__ = [
    "assert_event",
    "assert_no_event",
    "assert_sequence",
    "frame",
    "normalize",
    "pin_frames",
    "start_background_task",
    "CALCULATOR",
    "TOOL_NAME_ADD",
    "TOOL_NAME_MUL",
    "Add",
    "Mul",
    "CLAUDE_LINES",
    "FINAL",
    "INTERIM",
    "THINKING",
    "assistant_line",
    "CODE",
    "PROSE",
    "SEED",
    "sites_writing_a_repr",
    "FIXTURES",
    "REPLAY",
    "replaying",
    "arespond_respond_to",
    "channel_respond_to",
    "plain_respond_to",
    "cancel_on_creation",
    "hold_resumed_run_start",
    "NO_BUDGET_US",
    "run_as_recorded",
    "pair",
    "table_rows",
    "assert_schema_matches_literal",
    "at_root",
    "cancel_ctx",
    "golden_tool_schema",
    "mask_root",
    "observe",
    "outcome",
    "positional",
    "run_decoded",
]


def __getattr__(name: str) -> Any:
    if name not in __all__:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value: Any
    if name in (
        "assert_event",
        "assert_no_event",
        "assert_sequence",
        "frame",
        "normalize",
        "pin_frames",
    ):
        from . import assertions

        value = getattr(assertions, name)
    elif name == "start_background_task":
        from . import background_task_start

        value = background_task_start.start_background_task
    elif name in ("CALCULATOR", "TOOL_NAME_ADD", "TOOL_NAME_MUL", "Add", "Mul"):
        from . import calculator

        value = getattr(calculator, name)
    elif name in ("CLAUDE_LINES", "FINAL", "INTERIM", "THINKING", "assistant_line"):
        from . import claude_harness_lines

        value = getattr(claude_harness_lines, name)
    elif name in ("CODE", "PROSE", "SEED"):
        from . import claude_token_texts

        value = getattr(claude_token_texts, name)
    elif name == "sites_writing_a_repr":
        from . import exception_repr_sites

        value = exception_repr_sites.sites_writing_a_repr
    elif name in ("FIXTURES", "REPLAY", "replaying"):
        from . import harness_stream_replay

        value = getattr(harness_stream_replay, name)
    elif name in ("arespond_respond_to", "channel_respond_to", "plain_respond_to"):
        from . import responders

        value = getattr(responders, name)
    elif name in ("cancel_on_creation", "hold_resumed_run_start"):
        from . import runtime_faults

        value = getattr(runtime_faults, name)
    elif name in ("NO_BUDGET_US", "run_as_recorded"):
        from . import time_budget

        value = getattr(time_budget, name)
    elif name in ("pair", "table_rows"):
        from . import tool_argument_tables

        value = getattr(tool_argument_tables, name)
    else:
        from . import tool_arguments

        value = getattr(tool_arguments, name)
    globals()[name] = value
    return value
```

### Content assertions

- `sed -n 3p src/substrate/testing_support/__init__.py` prints `"""Test helpers substrate ships: record assertions, tool doubles, harness streams and faults."""`.
- `grep -cE '^(from|import) ' src/substrate/testing_support/__init__.py` prints `1` and `grep -c '^__all__ = \[' src/substrate/testing_support/__init__.py` prints `1` (the pass-1 gate's two marks).
- `sh -c "! grep -nE 'import_module|__import__' src/substrate/testing_support/__init__.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import sys, substrate.testing_support as t; assert not [m for m in sys.modules if m.startswith('substrate.testing_support.')]; assert 'pytest' not in sys.modules; assert len(t.__all__) == len(set(t.__all__)) == 42; from substrate.testing_support import assertions, runtime_faults, tool_arguments; assert t.pin_frames is assertions.pin_frames; assert t.cancel_on_creation is runtime_faults.cancel_on_creation; assert t.observe is tool_arguments.observe; assert all(getattr(t, n) is not None for n in t.__all__)"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.testing_support as t; getattr(t, 'nope')"` exits non-zero with `AttributeError: module 'substrate.testing_support' has no attribute 'nope'` (checked by `sh -c "! uv run --locked --extra dev --python 3.12 python -c \"import substrate.testing_support as t; t.nope\" 2>/dev/null"` returning 0).

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/testing_support/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/testing_support/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/testing_support/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_cancel_before_start.py tests/kernel/test_hold_resumed_run_start.py -q`

## observation contract

- The pytest command reports `4 passed`, as at `fbddbee4`. These two modules import the package itself (`from substrate.testing_support import runtime_faults`); every other importer names a submodule, which the change does not touch.
- No record changes by design. The full suite, `lint-imports` and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`testing_support/__init__.py` holds a description, an import, an `__all__` of the 42 public names and a lazy `__getattr__`; importing the package loads no submodule; every command above returns 0.

## notes

- Deck `DECK-chunk-2-testing-support.md`, instance E1; Settled T1 there says why the package is filled and not removed, and T2 why it states names and resolves them lazily.
- `__all__` lists names, not module names, on purpose: a module name in `__all__` would make `from . import assertions` inside `__getattr__` call `hasattr(package, "assertions")`, which calls `__getattr__("assertions")` again and recurses. Names keep the construction that `runtime/__init__.py` already uses.
- `frame` is the name `assertions.py:25` re-exports from `substrate.record.framing` (`from ..record.framing import frame as frame`); it is part of that module's surface and so of the package's.
- The form was checked on a two-module toy package in a scratch folder (ruff check, ruff format, `mypy --strict`, and the run-time behaviour above); the text above was checked with `ruff format --diff` and `ruff check` through stdin. Neither touched the tree.
- `W505` holds docstrings to 100 columns; line 3 is 96 columns.

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property).
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
