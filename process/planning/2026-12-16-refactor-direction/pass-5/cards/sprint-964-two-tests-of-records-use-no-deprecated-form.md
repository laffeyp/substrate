---
id: 964
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 964 — two tests of records use no deprecated form

*Committed in substrate-ui.*

## scope

The topology of `test_api_record_projection.py` passes no `baseline`, and `test_parked_session_record_sources_agree.py` counts kinds with a View made with `on` and `fold`. No other test hands a Topology its `baseline` or counts with a View of the old form.

## prerequisites

- 946, 957 (the places of the files)
- 961 (the imports stand at the top)

## context_files

- `../standards/python-form.md`, rules 12 and 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "`Topology.baseline`"
- `../substrate/src/substrate/view/view.py`, `../substrate/src/substrate/record/projections/summary.py`
- `tests/backend/runs/test_api_record_projection.py`
- `tests/topologies/session/session_records/test_parked_session_record_sources_agree.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Both files keep their tests, their cases and their assertions.
- Every kind of the parked session's record is counted, the lifecycle events among them.

## artifact contract

### Files created

- none

### Files modified

- `tests/backend/runs/test_api_record_projection.py`, one line
- `tests/topologies/session/session_records/test_parked_session_record_sources_agree.py`

### Edits

1. **`tests/backend/runs/test_api_record_projection.py`**. In `_BLOB_FINISHED`, this line goes:

```python
    baseline={"seed": 649},
```

2. **`tests/topologies/session/session_records/test_parked_session_record_sources_agree.py`**. Its imports. Old:

```python
from collections import Counter
from pathlib import Path

import pytest
from substrate import (
    KindCount,
    Record,
```

New:

```python
from collections import Counter
from pathlib import Path

import pytest
from substrate import (
    Event,
    Record,
    View,
    ViewName,
```

Old:

```python
@pytest.mark.parametrize("path", RECORDS, ids=lambda p: p.name)
def test_every_projection_agrees_across_record_path_and_envelope_list(path: Path) -> None:
```

New:

```python
def _counted(counts: Counter[str], event: Event) -> Counter[str]:
    return counts + Counter([event.kind])


def _count_of_each_kind() -> View[Counter[str]]:
    return View(ViewName("kinds"), Counter, Counter, on=HEARD, fold=_counted)


@pytest.mark.parametrize("path", RECORDS, ids=lambda p: p.name)
def test_every_projection_agrees_across_record_path_and_envelope_list(path: Path) -> None:
```

Old:

```python
        for kind, n in counts.items():
            assert view_at(source, last, KindCount(kind)) == n
        mid = last // 2
        for kind in counts:
            expected = sum(1 for e in envs if e["kind"] == kind and e["seq"] <= mid)
            assert view_at(source, mid, KindCount(kind)) == expected
```

New:

```python
        assert view_at(source, last, _count_of_each_kind()) == counts
        mid = last // 2
        expected = Counter(e["kind"] for e in envs if e["seq"] <= mid)
        assert view_at(source, mid, _count_of_each_kind()) == expected
```

Below `RECORDS`, new:

```python
HEARD = (
    ModelReply,
    ProducerCompleted,
    ProducerStarted,
    PromptComposed,
    PromptFragment,
    Returned,
    RunStarted,
    SessionStarted,
    TerminationMatched,
    TriggerFired,
    UserMessage,
)
```

Below the import from `substrate`, new:

```python
from substrate.event import (
    ProducerCompleted,
    ProducerStarted,
    RunStarted,
    TerminationMatched,
    TriggerFired,
)
from topologies.session.events import (
    ModelReply,
    PromptComposed,
    PromptFragment,
    Returned,
    SessionStarted,
    UserMessage,
)
```

3. `uv run --project . ruff format tests/backend/runs/test_api_record_projection.py tests/topologies/session/session_records/test_parked_session_record_sources_agree.py`

### Content assertions

- `sh -c '! git grep -nE "KindCount|KindBuffer|BufferView|PerKindLatest|StartedCompletedCounts" -- "tests/*.py"'`
- No test hands a Topology its `baseline`:

```
uv run --project . python - <<'PY'
import ast
import subprocess
from pathlib import Path

files = subprocess.run(["git", "ls-files", "tests/*.py"], capture_output=True, text=True, check=True)
left = [
    f"{path}:{node.lineno}"
    for path in files.stdout.splitlines()
    for node in ast.walk(ast.parse(Path(path).read_text(encoding="utf-8")))
    if isinstance(node, ast.Call)
    and getattr(node.func, "id", "") == "Topology"
    and {keyword.arg for keyword in node.keywords} & {"baseline", "external"}
]
assert left == [], left
PY
```

### Command exit codes

- `uv run --project . ruff check tests/backend/runs tests/topologies/session/session_records` returns 0
- `uv run --project . ruff format --check tests/backend/runs tests/topologies/session/session_records` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check tests/backend/runs/test_api_record_projection.py tests/topologies/session/session_records/test_parked_session_record_sources_agree.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/backend/runs/test_api_record_projection.py tests/topologies/session/session_records/test_parked_session_record_sources_agree.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The second file folds one View over an opened record, a path, the path's text and a list of events.

## rules

- 12: `View` with `on` and `fold` is the form substrate ships.
- 21: the kinds are counted once, by one View, where the old form needed one for each.

## done criteria

No test uses `Topology.baseline` or a View of the old form.

## notes

`Runtime.run` is a deprecated form too, in many more tests. Card 974 takes it out.

`kind_count` takes a type and counts one. This test counts every kind the record holds, so its View listens to them all. When the record held a kind that `HEARD` does not name, the two counts would differ and the test would fail.

The value 649 of the old `baseline` is read by no assertion. Each projection is compared with what substrate computes from the same record.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
