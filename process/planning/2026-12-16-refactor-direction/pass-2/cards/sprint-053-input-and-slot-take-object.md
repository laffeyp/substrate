# Sprint 053 — `check_input` and `Slot.decode` take `object`

---
id: 053
status: pending
phase: 2
pass_kind: architecture
---

## scope

`check_input` in `record/inputs.py` and `Slot.decode` in `route/route.py` each take any value and narrow it before use, the first with `isinstance`, the second with `msgspec.convert`. Their parameter becomes `object`. The checkable property: `ANN401` finds nothing in either file.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, section 7
- `src/substrate/record/inputs.py`
- `src/substrate/route/route.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the same inputs are accepted and refused, with the same messages
- a staged value decodes to the same value

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/inputs.py`
- `src/substrate/route/route.py`

### Edits

`src/substrate/record/inputs.py`, lines 7–16, old:

```python
from collections.abc import Mapping
from typing import Any

from msgspec import Struct

from ..event import BlobRef
from ..exceptions import InputTypeError


def check_input(obj: Any, path: str = "$") -> None:
```

New:

```python
from collections.abc import Mapping

from msgspec import Struct

from ..event import BlobRef
from ..exceptions import InputTypeError


def check_input(obj: object, path: str = "$") -> None:
```

`src/substrate/route/route.py`, line 29, old:

```python
    def decode(self, raw: Any) -> S:
```

New:

```python
    def decode(self, raw: object) -> S:
```

### Content assertions

- `grep -Fq "def check_input(obj: object, path: str" src/substrate/record/inputs.py` returns 0
- `grep -Fq "def decode(self, raw: object) -> S:" src/substrate/route/route.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/inputs.py src/substrate/route/route.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/inputs.py src/substrate/route/route.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/record/inputs.py src/substrate/route/route.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_input_check.py tests/route/test_routes.py` returns 0

## rules

- 16: `obj: object` and `raw: object` say that any value may come in, and the type checker holds the body to narrowing it.

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both parameters are `object`, and the checks return 0.

## notes

Form section 7, case 4. Existing pieces used: `isinstance` and `msgspec.convert`, already in the two bodies. `route.py` keeps its import of `Any` for `type[Any]`, which is not a finding. Both functions are touched on one line.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
