---
id: 906
status: pending
phase: 5
pass_kind: functional
---

# Sprint 906 — the shared store passes through three named steps

*Committed in substrate-ui.*

## scope

`play_shared_store` starts each daemon in turn and hands it to the function of its step: main writes, the branch goes on, main reads. An answer has a type, and the catch of every error says why it is there. Every check, message and recorded field stays.

## prerequisites

- 903 (`Answer` in `scene.py`)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/observation/shared_store.py`
- `harness/observation/scene.py`, as card 903 leaves it
- `tests/test_store_compatibility.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same requests go to the same daemons in the same order, and every comparison is made where it was.
- A failure is told as `<phase>: <error>: <text>`, with the phases `main_write`, `branch` and `main_read`, each held until the next begins.
- The names `test_store_compatibility.py` reads stay: `Events`, `STARTED`, `FINALISED`, `FIRST_TEXT`, `SECOND_TEXT`, `LAUNCHER`, `Session`, `verify_runs`, `compare_events`, `compare_sessions`, `play_shared_store`.

## artifact contract

### Files created

- none

### Files modified

- `harness/observation/shared_store.py`

### Edits

1. Its import of the scene. Old:

```python
from scene import parsed_stream
```

New:

```python
from scene import Answer, parsed_stream
```

2. In `Launch`. Old:

```python
    def call(self, path: str, body: dict[str, Any] | None = None) -> Any:
```

New:

```python
    def call(self, path: str, body: dict[str, Any] | None = None) -> Answer:
```

3. `play_shared_store`, whole, with the three steps and one check before it. New:

```python
def write_two_sessions(writer: Launch) -> tuple[Session, Session, Events]:
    resumed = writer.create("resumed")
    other = writer.create("other")
    writer.turn(resumed, FIRST_TEXT)
    writer.end(resumed)
    writer.turn(other, "another session from main")
    writer.end(other)
    return resumed, other, writer.events(resumed)


def go_on_with_the_store(
    editor: Launch, resumed: Session, other: Session, first: Events
) -> tuple[dict[str, str], Events]:
    editor.turn(resumed, SECOND_TEXT)
    final_sequence = editor.end(resumed)
    editor.application()
    parent, child = editor.delegate()
    sessions = editor.sessions()
    created = (resumed, other, parent, child)
    compare_sessions({item.identity: item.record for item in created}, sessions)
    complete = editor.events(resumed)
    verify_runs(first, complete, final_sequence)
    return sessions, complete


def read_the_store(
    reader: Launch, sessions: dict[str, str], resumed: Session, complete: Events
) -> None:
    compare_sessions(sessions, reader.sessions())
    compare_events(resumed, complete, reader.events(resumed))


def compare_files(before: dict[str, str], after: dict[str, str]) -> None:
    if before != after:
        difference = first_difference(before, after)
        raise AssertionError(f"main changed stored files: {difference}")


def play_shared_store(
    main: Path, branch: Path, main_python: str, branch_python: str
) -> dict[str, Any]:
    recording: dict[str, Any] = {"failed": ""}
    with tempfile.TemporaryDirectory(prefix="store-") as directory:
        root = Path(directory).resolve()
        try:
            phase = "main_write"
            with launch(root, phase, main, main_python, recording) as writer:
                resumed, other, first = write_two_sessions(writer)
            phase = "branch"
            with launch(root, phase, branch, branch_python, recording) as editor:
                sessions, complete = go_on_with_the_store(editor, resumed, other, first)
            before = recording["before"] = record_files(root / "state")
            if not any(name.endswith(".jsonl") for name in before):
                raise AssertionError("no record segments found")
            phase = "main_read"
            with launch(root, phase, main, main_python, recording) as reader:
                read_the_store(reader, sessions, resumed, complete)
            after = recording["after"] = record_files(root / "state")
            compare_files(before, after)
        except Exception as error:  # noqa: BLE001 — a hand-over that fails is a result of the run
            recording["failed"] = f"{phase}: {type(error).__name__}: {error}"
    return recording
```

4. The format:

```
uv run --project . ruff format harness/observation/shared_store.py
```

### Content assertions

- `sh -c '! grep -nE "noqa: BLE001$" harness/observation/shared_store.py'`
- The order of the requests is the old one, step by step. The command gives both forms a launch that writes down what it is asked and plays no daemon:

```
bash -c '
set -eu
git show HEAD:harness/observation/shared_store.py > harness/observation/shared_store_before.py
trap "rm harness/observation/shared_store_before.py" EXIT
PYTHONPATH=harness/observation:tests uv run --project . python - <<PY
from contextlib import contextmanager
from pathlib import Path
import shared_store, shared_store_before

def asked(store, broken):
    heard = []
    class Told:
        def __init__(self, name): self.name = name
        def note(self, *what): heard.append((self.name, *what))
        def create(self, name): self.note("create", name); return store.Session(name, name)
        def turn(self, session, text): self.note("turn", session.identity, text)
        def end(self, session): self.note("end", session.identity); return 5
        def application(self): self.note("application")
        def delegate(self): self.note("delegate"); return store.Session("p", "p"), store.Session("c", "c")
        def sessions(self): self.note("sessions"); return {name: name for name in ("resumed", "other", "p", "c")} if self.name != broken else {}
        def events(self, session):
            self.note("events", session.identity)
            runs = [{"seq": 0, "kind": store.STARTED, "payload": {"run_id": "1"}}, {"seq": 1, "kind": "UserMessage", "payload": {"text": store.FIRST_TEXT}}, {"seq": 2, "kind": store.FINALISED, "payload": {}},
                    {"seq": 3, "kind": store.STARTED, "payload": {"run_id": "2", "previous_run_id": "1"}}, {"seq": 4, "kind": "UserMessage", "payload": {"text": store.SECOND_TEXT}}, {"seq": 5, "kind": store.FINALISED, "payload": {}}]
            return runs[:3] if self.name == "main_write" else runs
    @contextmanager
    def launch(root, name, checkout, python, recording):
        heard.append((name, str(checkout), python)); yield Told(name)
    store.launch = launch
    store.record_files = lambda root: {"a.jsonl": "1"}
    return heard, store.play_shared_store(Path("m"), Path("b"), "mp", "bp")

for broken in (None, "branch", "main_read"):
    assert asked(shared_store, broken) == asked(shared_store_before, broken), broken
assert asked(shared_store, None)[1]["failed"] == ""
assert asked(shared_store, "main_read")[1]["failed"].startswith("main_read: AssertionError: ")
PY
'
```

### Command exit codes

- `uv run --project . ruff check harness/observation` returns 0
- `uv run --project . ruff format --check harness/observation` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 harness/observation/shared_store.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/observation/shared_store.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/test_store_compatibility.py tests/test_observation_tool.py -q -p no:cacheprovider` returns 0

## observation contract

The second assertion plays the whole hand-over with made-up launches, whole and broken at two places, and both forms ask and answer alike. The real one takes two checkouts with their own installed substrate, and a person starts it: `observe.py --scene shared_store --compare MAIN_UI BRANCH_UI`.

## rules

- 14: the function that starts the daemons names the steps; each step does its requests.
- 15: `Session` stays a `@dataclass` until after pass 6 (direction 27).
- 19: the one catch of every error carries its reason.

## done criteria

The file breaks no code of the standard, and the assertion on the order of requests passes.

## notes

`SECOND_TEXT` names a branch of an earlier refactor. It is a text the scene writes into a record and looks for there, and stays.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
