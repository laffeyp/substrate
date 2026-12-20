---
id: 333
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 333 — narration and the graphs are tested from outside

## scope

`tests/record/projections/test_narrate.py` counts the segments opened in place of replacing a private function, and imports at its top. `test_graph.py` asks for an error with `pytest.raises`, and tests each reason of a failed run by itself.

## prerequisites

- 331 (makes `tests/record/opened_segments.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/record/opened_segments.py`, as card 331 makes it
- `tests/record/projections/test_narrate.py`
- `tests/record/projections/test_graph.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No assertion goes. `test_a_path_reads_the_record_once_and_a_record_not_again` becomes two tests: `test_a_summary_of_a_path_reads_the_record_once` holds its first assertion, `test_an_open_record_is_not_read_again` its second.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/projections/test_narrate.py`
- `tests/record/projections/test_graph.py`

### Edits

**`test_narrate.py`**. Old:

```python
from substrate.record.record_reader import read_record
from substrate.record.projections.narration import narrate, narration_summary
from tests.record.frames import build_frame
from tests.record.record_topologies import committed_record
```

New:

```python
import copy

import pytest

from substrate.record.projections.narration import narrate, narration_summary
from substrate.record.projections.provenance import explain_producer, trace_ancestry
from substrate.record.read_model import Record
from substrate.record.record_reader import read_record
from tests.record.frames import build_frame
from tests.record.opened_segments import keep_opened_segments
from tests.record.record_topologies import committed_record
```

Old:

```python
    envelopes = list(read_record(REC))
    import copy

    before = copy.deepcopy(envelopes)
```

New:

```python
    envelopes = list(read_record(REC))
    before = copy.deepcopy(envelopes)
```

Old:

```python
    from substrate.record.projections.provenance import explain_producer, trace_ancestry
    from substrate.record.read_model import Record

    rec = Record.open(REC)
```

New:

```python
    rec = Record.open(REC)
```

Old:

```python
def test_a_path_reads_the_record_once_and_a_record_not_again(monkeypatch) -> None:
    import substrate.record.read_model as read_model
    from substrate.record.projections.provenance import trace_ancestry
    from substrate.record.read_model import Record

    reads = []
    real = read_model._read_record_raw
    monkeypatch.setattr(
        read_model, "_read_record_raw", lambda root: reads.append(root) or real(root)
    )
    instance = next(
        e.payload.instance for e in Record.open(REC).events() if e.kind == "substrate.TriggerFired"
    )
    reads.clear()
    narration_summary(REC)
    assert len(reads) == 1
    rec = Record.open(REC)
    reads.clear()
    list(narrate(rec))
    narration_summary(rec)
    trace_ancestry(rec, instance)
    assert reads == []
```

New:

```python
def test_a_summary_of_a_path_reads_the_record_once(monkeypatch: pytest.MonkeyPatch) -> None:
    opened = keep_opened_segments(monkeypatch)

    narration_summary(REC)

    assert len(opened) == 1


def test_an_open_record_is_not_read_again(monkeypatch: pytest.MonkeyPatch) -> None:
    rec = Record.open(REC)
    instance = next(e.payload.instance for e in rec.events() if e.kind == "substrate.TriggerFired")
    opened = keep_opened_segments(monkeypatch)

    list(narrate(rec))
    narration_summary(rec)
    trace_ancestry(rec, instance)

    assert opened == []
```

**`test_graph.py`**. Old:

```python
import pathlib

from substrate.record.record_reader import read_record
```

New:

```python
import pytest

from substrate.record.record_reader import read_record
```

Old:

```python
    try:
        topology_graph([{"seq": 0, "kind": "NotARunStart", "payload": {}}])
    except RecordIncompleteError as e:
        assert "RunStarted" in str(e)
        assert isinstance(e, SubstrateError)
    else:
        raise AssertionError("expected RecordIncompleteError for a record with no manifest")
```

New:

```python
    with pytest.raises(RecordIncompleteError, match="RunStarted") as raised:
        topology_graph([{"seq": 0, "kind": "NotARunStart", "payload": {}}])

    assert isinstance(raised.value, SubstrateError)
```

Old:

```python
def test_run_graph_run_level_failure_is_status_failed() -> None:
    for reason in ("kernel_error", "stuck_quiescent", "view_failure"):
        frames = [
            build_frame(0, "substrate.RunStarted", _RUN_STARTED_PAYLOAD),
            build_frame(1, "substrate.RunFinalised", {"reason": reason}),
        ]
        g = run_graph(frames)
        assert g.status == "failed", reason
        assert g.final_reason == reason
```

New:

```python
@pytest.mark.parametrize("reason", ["kernel_error", "stuck_quiescent", "view_failure"])
def test_run_graph_run_level_failure_is_status_failed(reason: str) -> None:
    frames = [
        build_frame(0, "substrate.RunStarted", _RUN_STARTED_PAYLOAD),
        build_frame(1, "substrate.RunFinalised", {"reason": reason}),
    ]

    g = run_graph(frames)

    assert g.status == "failed"
    assert g.final_reason == reason
```

Old:

```python
def test_run_graph_accepts_path_and_iterable(tmp_path: pathlib.Path) -> None:
```

New:

```python
def test_run_graph_accepts_path_and_iterable() -> None:
```

### Content assertions

- `sh -c '! grep -n "_read_record_raw\|^    import \|^    from " tests/record/projections/test_narrate.py'`
- `sh -c '! grep -n "raise AssertionError" tests/record/projections/test_graph.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/projections` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/record/projections` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/projections` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/projections tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 21: one behavior in each test; no private function replaced.
- 12: `pytest.raises` and `pytest.mark.parametrize`, and `keep_opened_segments` of card 331.
- 9: imports at the top.

## done criteria

No test of the projections names a private function or imports inside a function.

## notes

`tests/record/projections/test_summary.py` was read and breaks no rule.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
