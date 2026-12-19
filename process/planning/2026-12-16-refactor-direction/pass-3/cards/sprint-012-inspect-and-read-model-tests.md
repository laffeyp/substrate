---
id: 012
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 012 — the inspection and read-model tests use the new names

## scope

`tests/record/test_inspect.py` and `tests/record/test_record_read_model.py` catch `ProducerNotFoundError` and `SequenceOutOfRangeError`. The second also imports `BLOB_THRESHOLD_BYTES` from `record/record_writer.py`. Neither file names an old error name or the threshold's old path.

## prerequisites

- 001 (adds the two error names)
- 006 (puts `BLOB_THRESHOLD_BYTES` in `record/record_writer.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/exceptions.py`
- `tests/record/test_inspect.py`
- `tests/record/test_record_read_model.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed or renamed.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_inspect.py`
- `tests/record/test_record_read_model.py`

### Edits

**`tests/record/test_inspect.py`**, line 9. Old:

```python
from msgspec import Struct
```

New:

```python
import pytest
from msgspec import Struct
```

**`tests/record/test_inspect.py`**, line 22 before the edit above. Old:

```python
from substrate.exceptions import ProducerNotFound, SequenceOutOfRange
```

New:

```python
from substrate.exceptions import ProducerNotFoundError, SequenceOutOfRangeError
```

**`tests/record/test_inspect.py`**, lines 128–134 before the edits above. Old:

```python
async def test_explain_producer_unknown_raises(tmp_path):
    await Runtime(tmp_path / "run").run(_doubler_topo)
    try:
        explain_producer(tmp_path / "run", "definitely-not-a-real-instance")
        raise AssertionError("expected ProducerNotFound")
    except ProducerNotFound:
        pass
```

New:

```python
async def test_explain_producer_unknown_raises(tmp_path):
    await Runtime(tmp_path / "run").run(_doubler_topo)

    with pytest.raises(ProducerNotFoundError):
        explain_producer(tmp_path / "run", "definitely-not-a-real-instance")
```

**`tests/record/test_inspect.py`**, lines 148–155 before the edits above. Old:

```python
async def test_view_at_out_of_range_raises(tmp_path):
    await Runtime(tmp_path / "run").run(_doubler_topo)
    last = max(e["seq"] for e in read_record(tmp_path / "run"))
    try:
        view_at(tmp_path / "run", last + 100, KindCount("CountReached"))
        raise AssertionError("expected SequenceOutOfRange")
    except SequenceOutOfRange:
        pass
```

New:

```python
async def test_view_at_out_of_range_raises(tmp_path):
    await Runtime(tmp_path / "run").run(_doubler_topo)
    last = max(e["seq"] for e in read_record(tmp_path / "run"))

    with pytest.raises(SequenceOutOfRangeError):
        view_at(tmp_path / "run", last + 100, KindCount("CountReached"))
```

**`tests/record/test_record_read_model.py`**, line 17. Old:

```python
from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
```

New:

```python
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES
```

**`tests/record/test_record_read_model.py`**, line 23. Old:

```python
from substrate.exceptions import ProducerNotFound
```

New:

```python
from substrate.exceptions import ProducerNotFoundError
```

**`tests/record/test_record_read_model.py`**, line 75. Old:

```python
    with pytest.raises(ProducerNotFound):
```

New:

```python
    with pytest.raises(ProducerNotFoundError):
```

### Content assertions

- `sh -c '! grep -nwE "ProducerNotFound|SequenceOutOfRange|payload_resolution" tests/record/test_inspect.py tests/record/test_record_read_model.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_inspect.py tests/record/test_record_read_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_inspect.py tests/record/test_record_read_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_inspect.py tests/record/test_record_read_model.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the two rewritten tests use pytest's own `raises` in place of a hand-written check.
- 21: each reads as setup, action, result.

## done criteria

The two files read the names where they now live, and every test passes.

## notes

`CHUNKS.md` lists both files under `callers` too; these are the only names of this group's in them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
