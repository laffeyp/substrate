# Sprint 006 — `NonCanonicalValueError` joins the exceptions module

```yaml
---
id: 006
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `2f3fb7fc` as sprints 001 and 005 leave it.

## scope

Move the class `NonCanonicalValueError` from `src/substrate/encoding.py` to `src/substrate/exceptions.py`; `encoding.py` imports it back under the same name. The property to check: `substrate.encoding.NonCanonicalValueError is substrate.exceptions.NonCanonicalValueError`, and `encoding.py` defines no exception class.

## prerequisites

- 001 (`src/substrate/exceptions.py` exists)
- 005 (`src/substrate/encoding.py` exists)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/encoding.py`
- `src/substrate/exceptions.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- The class keeps its base (`ValueError`), its `__init__` and its `at_path` attribute.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/encoding.py`
- `src/substrate/exceptions.py`

### Steps

1. In `src/substrate/encoding.py`, delete these four lines and the two blank lines after them:

```python
class NonCanonicalValueError(ValueError):
    def __init__(self, message: str, at_path: str) -> None:
        super().__init__(f"{message} (at {at_path})")
        self.at_path = at_path
```

2. In the same file, add one import line under `from .event import InvalidReason`, so the three local imports read:

```python
from .limits import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN
from .event import InvalidReason
from .exceptions import NonCanonicalValueError as NonCanonicalValueError
```

   The `as NonCanonicalValueError` form is what makes `mypy --strict` treat the name as exported from `substrate.encoding`; `src/substrate/_support/encoding.py` imports it from there.
3. At the end of `src/substrate/exceptions.py`, after `class SequenceOutOfRange`, add two blank lines and the four lines removed in step 1, unchanged.
4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/encoding.py src/substrate/exceptions.py`.

### Content assertions

- `grep -c '^class NonCanonicalValueError(ValueError):$' src/substrate/exceptions.py` prints `1`.
- `grep -c '^class ' src/substrate/exceptions.py` prints `16`.
- `sh -c "! grep -q '^class NonCanonicalValueError' src/substrate/encoding.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.encoding as e, substrate.exceptions as x, substrate._support.encoding as o; assert e.NonCanonicalValueError is x.NonCanonicalValueError is o.NonCanonicalValueError; assert x.NonCanonicalValueError('m', '\$.a').at_path == '\$.a'"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_encoding.py tests/kernel/test_robustness_ingestion.py tests/kernel/test_error_hierarchy.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

`exceptions.py` holds 16 classes, `encoding.py` holds none of them, the name resolves to one object from all three paths, and every command above returns 0.

## notes

- Inventory instance X1.
- `exceptions.py` imports nothing from the package, so `encoding.py` importing it adds no cycle.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
