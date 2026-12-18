# Sprint 055 — `divergence.py` names its types and asks `is_reserved`

---
id: 055
status: pending
phase: 2
pass_kind: architecture
---

## scope

Bring `record/projections/divergence.py` to the form: the two comparators name the record sources they accept, the functions that take any payload take `object`, and the lifecycle test is `is_reserved`. The checkable property: `ANN401` finds nothing in the file and the string `"substrate."` is not in it.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, sections 6 and 7
- `src/substrate/event/kinds.py`
- `src/substrate/record/projections/divergence.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the two comparators report the same differences for the same two records
- `frame_sort_key` and the payload hash of a frame are unchanged

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/projections/divergence.py`

### Edits

Lines 7–15, old:

```python
import json
import re
from pathlib import Path
from typing import Any

from msgspec import Struct

from ...encoding import content_hash
from ..record_reader import load_envelopes
```

New:

```python
import json
import re
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from msgspec import Struct

from ...encoding import content_hash
from ...event.kinds import is_reserved
from ..record_reader import load_envelopes
```

Line 37, old:

```python
def first_divergence(rec_a: Any, rec_b: Any) -> Divergence | None:
```

New:

```python
def first_divergence(
    rec_a: Path | str | Iterable[dict[str, Any]], rec_b: Path | str | Iterable[dict[str, Any]]
) -> Divergence | None:
```

Lines 76–78, old:

```python
def all_divergences(
    rec_a: Any, rec_b: Any, name_map: dict[str, str] | None = None
) -> list[FrameDiff]:
```

New:

```python
def all_divergences(
    rec_a: Path | str | Iterable[dict[str, Any]],
    rec_b: Path | str | Iterable[dict[str, Any]],
    name_map: dict[str, str] | None = None,
) -> list[FrameDiff]:
```

Line 101, old:

```python
        pa = _apply_name_map(ea.get("kind"), _normalized_payload(ea), name_map)
```

New:

```python
        pa = _apply_name_map(str(ea.get("kind")), _normalized_payload(ea), name_map)
```

Line 140, old:

```python
def error_sentinel(value: Any) -> str:
```

New:

```python
def error_sentinel(value: object) -> str:
```

Line 147, old:

```python
def _d8_normalize_lifecycle(payload: Any) -> Any:
```

New:

```python
def _d8_normalize_lifecycle(payload: object) -> object:
```

Lines 163–165, old:

```python
def _normalized_payload(envelope: dict[str, Any]) -> Any:
    payload = envelope.get("payload")
    if str(envelope.get("kind", "")).startswith("substrate."):
```

New:

```python
def _normalized_payload(envelope: dict[str, Any]) -> object:
    payload = envelope.get("payload")
    if is_reserved(str(envelope.get("kind", ""))):
```

Lines 189–190, old:

```python
def _apply_name_map(kind: Any, payload: Any, name_map: dict[str, str]) -> Any:
    if not name_map or not str(kind).startswith("substrate."):
```

New:

```python
def _apply_name_map(kind: str, payload: object, name_map: dict[str, str]) -> object:
    if not name_map or not is_reserved(kind):
```

Line 195, old:

```python
def _map_names(value: Any, name_map: dict[str, str], key: str | None = None) -> Any:
```

New:

```python
def _map_names(value: object, name_map: dict[str, str], key: str | None = None) -> object:
```

Line 208, old:

```python
    index: int, seq: int, kind_a: str | None, kind_b: str | None, pa: Any, pb: Any
```

New:

```python
    index: int, seq: int, kind_a: str | None, kind_b: str | None, pa: object, pb: object
```

### Content assertions

- `grep -Fq "def _apply_name_map(kind: str, payload: object, name_map: dict[str, str]) -> object:" src/substrate/record/projections/divergence.py` returns 0
- `grep -Fq "from ...event.kinds import is_reserved" src/substrate/record/projections/divergence.py` returns 0
- `sh -c '! grep -Fq "\"substrate.\"" src/substrate/record/projections/divergence.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/projections/divergence.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/projections/divergence.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/record/projections/divergence.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_inspect.py tests/record/test_record_comparator.py tests/runtime/test_errors_name_the_value.py tests/runtime/test_failure_frames.py tests/examples/test_golden_master.py` returns 0

## rules

- 12: `is_reserved(kind)` replaces two written-out tests of the prefix.
- 16: `kind: str` in `_apply_name_map`: the caller turns the frame's kind into a string once, and the function trusts the type.
- 16: `payload: object` and `value: object` are narrowed by the `isinstance` tests the bodies already hold.

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file is at the form for sections 6 and 7, and the checks return 0.

## notes

Form section 7: case 1 for the records and the kind, case 4 for the payloads. The source type is written as `Record.of`, `replay` and `view_at` write it. A frame with no `kind` gives `str(None)`, as `_apply_name_map` gave before. Every function but `_apply_name_map` and `_normalized_payload` is touched on its signature or one line only and keeps its body. `FrameDiff.value_a` and `value_b` are fields, not findings, and stay.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
