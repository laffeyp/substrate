# Sprint 013 — `EmbeddedRunFailed` and `InnerRootRequired` move to `src/substrate/exceptions.py`

```yaml
---
id: 013
status: pending
phase: 1
pass_kind: architecture
kind: move
---
```

## scope

Move `class EmbeddedRunFailed(SubstrateError)` and `class InnerRootRequired(ValueError)` from `src/substrate/producer/embedded.py` to the end of `src/substrate/exceptions.py`; `embedded.py` imports both back under the same names. The property to check: `substrate.producer.embedded.EmbeddedRunFailed is substrate.exceptions.EmbeddedRunFailed`, and the same for `InnerRootRequired`.

## prerequisites

- 012

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/producer/embedded.py`
- `src/substrate/exceptions.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `EmbeddedRunFailed` keeps its `__init__(self, message, *, inner_run_id, inner_root)` and its two attributes; `InnerRootRequired` stays a `ValueError`.
- Both stay importable from `substrate.producer.embedded` and from `substrate`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/exceptions.py` — append, after two blank lines, the six lines of `class EmbeddedRunFailed` copied from `embedded.py` (from `class EmbeddedRunFailed(SubstrateError):` through `self.inner_root = inner_root`), two blank lines, then:

  ```python
  class InnerRootRequired(ValueError):
      pass
  ```

- `src/substrate/producer/embedded.py`:
  - delete the six lines of `class EmbeddedRunFailed` and the two blank lines after them;
  - delete the two lines `class InnerRootRequired(ValueError):` and `    pass` and the two blank lines after them;
  - replace the line `from .._support.errors import SubstrateError` with the two lines `from ..exceptions import EmbeddedRunFailed as EmbeddedRunFailed` and `from ..exceptions import InnerRootRequired as InnerRootRequired`.

### Content assertions

- `grep -c "^class EmbeddedRunFailed\|^class InnerRootRequired" src/substrate/exceptions.py` prints `2`; the same `grep` on `src/substrate/producer/embedded.py` prints `0`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.exceptions as n, substrate.producer.embedded as o; assert o.EmbeddedRunFailed is n.EmbeddedRunFailed is substrate.EmbeddedRunFailed and o.InnerRootRequired is n.InnerRootRequired and issubclass(n.InnerRootRequired, ValueError)"` returns 0.

### Command exit codes

Each command is run as `uv run --locked --extra dev --python 3.12 <command>`.

- `python -m pytest tests/library/test_composition.py tests/kernel/test_error_hierarchy.py tests/test_public_api.py -q` returns 0
- `ruff check .` returns 0
- `ruff format --check .` returns 0
- `mypy` returns 0
- `lint-imports` returns 0

## observation contract

`uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line is `12 of 12 records match their committed form`. No record changes.

## done criteria

Both classes are defined once, in `exceptions.py`, and both import paths give the same classes.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; no UI, no SDK.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] `pass_kind: architecture`: the observation contract names the run-record comparison.
- [x] Sprint sweet spot honored: 2 files changed, one concept.
