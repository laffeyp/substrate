# Sprint 012 — the embedded-run exceptions join the exceptions module

```yaml
---
id: 012
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `2f3fb7fc` as sprints 001 and 006 leave it.

## scope

Move the classes `EmbeddedRunFailed` and `InnerRootRequired` from `src/substrate/producer/embedded.py` to `src/substrate/exceptions.py`; `embedded.py` imports them back under the same names. The property to check: each name is one object whether read from `substrate.producer.embedded`, `substrate.exceptions` or `substrate`, and `embedded.py` defines no exception class.

## prerequisites

- 001
- 006 (so that `exceptions.py` holds 16 classes before this card and 18 after)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/producer/embedded.py` (260 lines)
- `src/substrate/exceptions.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `EmbeddedRunFailed` keeps its base `SubstrateError`, its keyword-only `inner_run_id` and `inner_root`, and both attributes; `runtime/producer_supervisor.py` reads `inner_run_id` from it. `InnerRootRequired` keeps its base `ValueError`.
- The docstring of `embedded.py` (lines 3–42) and NOTE 13 (lines 44–47) are not touched.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/embedded.py`
- `src/substrate/exceptions.py`

### Steps

1. In `src/substrate/producer/embedded.py`, change line 60.

   Old:

```python
from .._support.errors import SubstrateError
```

   New:

```python
from ..exceptions import (
    EmbeddedRunFailed as EmbeddedRunFailed,
    InnerRootRequired as InnerRootRequired,
)
```

2. In the same file, delete these five lines (lines 69–73) and the two blank lines after them, so that `def _default_transform` follows `ExportRule = ...` after two blank lines:

```python
class EmbeddedRunFailed(SubstrateError):
    def __init__(self, message: str, *, inner_run_id: str, inner_root: str) -> None:
        super().__init__(message)
        self.inner_run_id = inner_run_id
        self.inner_root = inner_root
```

3. In the same file, delete these two lines (lines 236–237 before step 2) and the two blank lines after them, so that `class EmbeddedInput(Struct, frozen=True):` follows `    return start` after two blank lines:

```python
class InnerRootRequired(ValueError):
    pass
```

4. At the end of `src/substrate/exceptions.py`, add two blank lines, the five lines of step 2, two blank lines, and the two lines of step 3, all unchanged.
5. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/producer/embedded.py src/substrate/exceptions.py`.

### Content assertions

- `grep -c '^class ' src/substrate/exceptions.py` prints `18`.
- `grep -c '^class EmbeddedRunFailed(SubstrateError):$' src/substrate/exceptions.py` prints `1`.
- `grep -c '^class InnerRootRequired(ValueError):$' src/substrate/exceptions.py` prints `1`.
- `sh -c "! grep -qE '^class (EmbeddedRunFailed|InnerRootRequired)' src/substrate/producer/embedded.py"` returns 0.
- `grep -c '^# NOTE:' src/substrate/producer/embedded.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.producer.embedded as o, substrate.exceptions as n; assert o.EmbeddedRunFailed is n.EmbeddedRunFailed is substrate.EmbeddedRunFailed; assert o.InnerRootRequired is n.InnerRootRequired is substrate.InnerRootRequired; e = n.EmbeddedRunFailed('m', inner_run_id='r', inner_root='/x'); assert (e.inner_run_id, e.inner_root) == ('r', '/x')"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/embedded.py src/substrate/exceptions.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/embedded.py src/substrate/exceptions.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/producer/embedded.py src/substrate/exceptions.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/library/test_composition.py tests/kernel/test_to_registration.py tests/kernel/test_error_hierarchy.py tests/test_public_api.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`exceptions.py` holds 18 classes, `embedded.py` re-exports the two it used to define, and every command above returns 0.

## notes

- Inventory instances X4 and X5. The embedded-run code leaves `producer/` for a root module when `producer/` is collapsed (deck, remaining cards), so its exceptions belong to the root package's exceptions module (deck, Settled 4 and 10).
- `substrate.producer.embedded` is one layer above `substrate._support` and `substrate.event` in the import contract; importing `substrate.exceptions`, which imports nothing, adds no edge the contract forbids.
- Conformance check 7 runs an embedded run; it runs at chunk close (direction 25), and `tests/library/test_composition.py` covers the embedded run here.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
