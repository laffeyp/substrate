---
id: 975
status: pending
phase: 5
pass_kind: functional
---

# Sprint 975 — a demo record holds no baseline

*Committed in substrate-ui.*

## scope

`solo_chat_topology` of `gen_demo_records.py` passes no `baseline`, the last use of `Topology.baseline` in the app. `test_read_api.py` asks the routes for the baseline of a record that an earlier version wrote, whose `RunStarted` holds one.

## prerequisites

- 445 (the routes read the baseline from `SessionStarted`, and from `RunStarted` in a record whose `SessionStarted` has none)
- 446, 964 (the session and a test pass none)
- 857 (writes `solo_chat_topology`)
- 946 (the place of the test)
- 961, 965, 972 (change the test)

## context_files

- `../standards/python-form.md`, rules 16 and 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "`Topology.baseline`"
- `scripts/generate/gen_demo_records.py`, `solo_chat_topology`
- `topologies/session/session_records/views.py`, `_baseline`
- `tests/backend/runs/test_read_api.py`

## signal contract

### Emits

- none; no tag of the trace changes

### Consumes

- the files under `context_files`

### Invariants

- The eleven demo records keep their names, their events and their outcome, but for the `baseline` of one `RunStarted`.
- Every test of `test_read_api.py` stays. `test_io_endpoint_derives_input_and_outputs` keeps its other assertions, and the one on the baseline moves to a test of its own.
- The golden record under `harness/fixtures/` is read and not changed.

## artifact contract

### Files created

- none

### Files modified

- `scripts/generate/gen_demo_records.py`, one line
- `tests/backend/runs/test_read_api.py`

### Edits

1. **`scripts/generate/gen_demo_records.py`**. In `solo_chat_topology`, this line goes:

```python
        baseline={"dataset": "q3_incidents", "seed": 42},
```

2. **`tests/backend/runs/test_read_api.py`**. In `test_io_endpoint_derives_input_and_outputs`, this line goes:

```python
    assert solo["baseline"] == {"dataset": "q3_incidents", "seed": 42}
```

Directly after `CODE_REVIEW_RECORD`, new:

```python
OLD_SESSION_RECORD = (
    Path(__file__).resolve().parents[3]
    / "harness"
    / "fixtures"
    / "golden_master"
    / "records"
    / "scripted-session"
    / "record"
)
```

Directly above `test_io_endpoint_derives_input_and_outputs`, new:

```python
@pytest.fixture
def baseline_of_an_old_run() -> Iterator[dict[str, str]]:
    record = state_folders.runs_dir() / "old_run.record"
    record.mkdir()
    shutil.copy(OLD_SESSION_RECORD / "manifest.json", record)
    segment = "events-000001.open.jsonl"
    with (OLD_SESSION_RECORD / segment).open(encoding="utf-8") as events:
        run_started = events.readline()
    (record / segment).write_text(run_started, encoding="utf-8")
    yield json.loads(run_started)["payload"]["baseline"]
    shutil.rmtree(record)


@pytest.mark.parametrize("projection", ["io", "topology_graph"])
def test_the_baseline_of_an_old_run_is_served(
    base: str, baseline_of_an_old_run: dict[str, str], projection: str
) -> None:
    shown = get(base, f"/api/records/old_run/{projection}")
    assert baseline_of_an_old_run["date"] == "2026-12-05"
    assert shown["baseline"] == baseline_of_an_old_run
```

3. The format:

```
uv run --project . ruff format scripts/generate/gen_demo_records.py tests/backend/runs/test_read_api.py
```

### Content assertions

- `sh -c '! grep -n "baseline" scripts/generate/gen_demo_records.py'`
- **Nothing in the app's Python hands a Topology its baseline:**

```
uv run --project . python - <<'PY'
import ast
import subprocess
from pathlib import Path

files = subprocess.run(
    ["git", "ls-files", "*.py", ":(exclude)_deprecated", ":(exclude)runs", ":(exclude)process"],
    capture_output=True,
    text=True,
    check=True,
)
left = [
    f"{path}:{node.lineno}"
    for path in files.stdout.splitlines()
    for node in ast.walk(ast.parse(Path(path).read_text(encoding="utf-8")))
    if isinstance(node, ast.Call)
    and getattr(node.func, "id", getattr(node.func, "attr", "")) == "Topology"
    and "baseline" in {keyword.arg for keyword in node.keywords}
]
assert left == [], left
PY
```

- The demos are written, and no `RunStarted` among them holds a baseline:

```
demo="$(mktemp -d)"
uv run --project . python scripts/generate/gen_demo_records.py "$demo"
uv run --project . python - "$demo" <<'PY'
import sys
from pathlib import Path

from substrate import RUN_STARTED, read_record

records = sorted(Path(sys.argv[1]).glob("*.record"))
assert len(records) == 11, records
for record in records:
    (started,) = [event for event in read_record(record) if event["kind"] == RUN_STARTED]
    assert not started["payload"].get("baseline"), record.name
PY
```

- `git diff HEAD --quiet -- harness/fixtures` returns 0

### Command exit codes

- `uv run --project . ruff check scripts/generate/gen_demo_records.py tests/backend/runs/test_read_api.py` returns 0
- `uv run --project . ruff format --check scripts/generate/gen_demo_records.py tests/backend/runs/test_read_api.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/generate/gen_demo_records.py tests/backend/runs/test_read_api.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/backend/runs -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

The new test asks `/api/records/old_run/io` and `/api/records/old_run/topology_graph` over HTTP, which the Structure page reads, and gets the baseline that the old run's `RunStarted` holds: the date, the driver, the host and the folders of 5 December 2026.

## rules

- 16: the session's baseline has one home, `SessionStarted`. `RunStarted.baseline` is read for old records and written by nobody.
- 21: one test asks one thing, and the reading of old records has a test that names it.

## done criteria

Nothing in the app passes `Topology.baseline`, and the routes still show the baseline of an old record.

## notes

The old record is `scripted-session` of the golden master, committed on 5 December 2026. Of the records that the tests and the harness keep, it is the one whose `RunStarted` holds a baseline that is not empty. Two older captures of the same session are under `process/`.

Its `SessionStarted` holds the same baseline, and the routes read that one first. Served whole, it would pass with the reading of `RunStarted` gone. So the test serves the record's first line as that version wrote it, its `RunStarted`, with its manifest: a run that had only begun.

Card 857 left the parameter in and says that this card takes it out. Pass 6 takes `baseline` out of `Topology` and out of `RunStarted`, and a record that holds the field still reads; this test stays for that.

Card 998 comes later. It takes four other tests out of `test_read_api.py` and quotes none of the lines changed here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
