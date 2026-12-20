---
id: 938
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 938 — the two session shapes are run by their topology

*Committed in substrate-ui.*

## scope

`harness/shakeout/fixtures/write_session_shapes.py` runs each of its two topologies with `Topology.run`, gives its Producer's input a type, and says what it writes without history. The two sessions it writes stay.

## prerequisites

- 419 (imports each name from its own home)
- 463, 551–583 (leave the modules it imports where they are)
- 876

## context_files

- `../standards/python-form.md`, rules 8, 12 and 16
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/shakeout/fixtures/write_session_shapes.py`, as card 419 leaves it: `all_completed` and `Runtime` come from `substrate`
- `../substrate/src/substrate/topology/topology.py`, `Topology.run`
- `tests/test_harness_session_shapes_fixture.py`, at the place it has when this card runs

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The records hold the same events in the same order under the same names. `Topology.run` makes the same persistent `Runtime` and runs it with the same name.
- The script prints the same JSON on one line and reads the same variable, `SUBSTRATE_HOME`.

## artifact contract

### Files created

- none

### Files modified

- `harness/shakeout/fixtures/write_session_shapes.py`

### Edits

1. The docstring, whole. New:

```python
"""Write two finished sessions into $SUBSTRATE_HOME, and print their ids as JSON.

Both hold the same two turns. `old` holds the shape of the first sessions: a turn ends with
ModelReply, FinalAnswer (the same text) and Park. `new` holds today's: a ModelReply for each model
call, with its stop_reason and usage, and Returned at the end of the turn; it opens with the
SessionWarning that a prompt source writes when it fails. A topology of one Producer yields the
events of each, so substrate writes the records, and the window can attach to them.

The gate both_session_shapes runs it: python harness/shakeout/fixtures/write_session_shapes.py
"""
```

2. The name `Runtime` goes from the import of `substrate`: `from substrate import all_completed, Runtime` becomes

```python
from substrate import all_completed
```

3. In `_topology`. Old:

```python
    async def fixture(_inp: Any) -> AsyncIterator[Any]:
```

New:

```python
    async def fixture(_started: dict[str, object]) -> AsyncIterator[Any]:
```

4. In `main`, the statement `asyncio.run(…)`, whole, which calls `Runtime(Path(manifest.record_root), persistent=True).run(_topology(events), name="session")`. New:

```python
        record_root = Path(manifest.record_root)
        asyncio.run(_topology(events).run(record_root, name="session", persistent=True))
```

### Content assertions

- `sh -c '! grep -nE "Runtime|U119|K263|v0\.3|_inp\b" harness/shakeout/fixtures/write_session_shapes.py'`
- Before the commit, the old script and the new one write the same kinds at the same sequence numbers, and the same ten events of the session in each record:

```
uv run --project . python -c '
import json, os, subprocess, sys, tempfile
from pathlib import Path
from substrate import read_record
name = "harness/shakeout/fixtures/write_session_shapes.py"
SAID = {"UserMessage", "ModelReply", "ToolCall", "ToolResult", "FinalAnswer", "Park", "Returned", "SessionWarning"}
def written(text):
    home = Path(tempfile.mkdtemp())
    script = home / "script.py"
    script.write_text(text)
    settings = {**os.environ, "SUBSTRATE_HOME": str(home), "PYTHONPATH": os.getcwd()}
    done = subprocess.run([sys.executable, str(script)], env=settings, capture_output=True, text=True, check=True)
    records = {label: list(read_record(home / "sessions" / sid / "record")) for label, sid in json.loads(done.stdout).items()}
    return {label: [(e["seq"], e["kind"], e["payload"] if e["kind"] in SAID else None) for e in events] for label, events in records.items()}
old = written(subprocess.run(["git", "show", f"HEAD:{name}"], capture_output=True, text=True, check=True).stdout)
new = written(Path(name).read_text())
assert old == new, (old, new)
assert [sum(kind in SAID for _, kind, _ in events) for events in new.values()] == [10, 10]
'
```

### Command exit codes

Each returns 0:

- `sh -c 'uv run --project . python -m pytest "$(git ls-files "tests/**test_harness_session_shapes_fixture.py" "tests/test_harness_session_shapes_fixture.py" | head -1)" -q -p no:cacheprovider'`
- `uv run --project . ruff check harness/shakeout/fixtures/write_session_shapes.py`
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006 harness/shakeout/fixtures/write_session_shapes.py`
- `uv run --project . ruff format --check harness/shakeout/fixtures/write_session_shapes.py`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/shakeout/fixtures/write_session_shapes.py`
- `uv run --project . python scripts/checks/check_names.py`
- `npm run typecheck`
- `uv run --project . python scripts/checks/check_gate_index.py`

## observation contract

For the close of the pass: `npx tsx harness/run_gates.ts --names both_session_shapes`. It reads both sessions in the window, prints its line `ok` as before and exits 0.

## rules

- 8: the description says what is written, with no version, no ticket and no decision number.
- 12: `Topology.run` runs a topology on a record; the plan takes `Runtime.run` away as a public entry in pass 6.
- 16: the input has a type, and `ANN401` finds nothing.

## done criteria

The fixture uses no form that pass 6 removes, and every code of the standard passes on it.

## notes

The file is in neither list of the group `harness`. It holds the one finding of `ANN401` outside `harness/observation/`, so card 940 needs it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract names the runs for the close.
- [x] One file, one concept.
