---
id: 903
status: pending
phase: 5
pass_kind: functional
---

# Sprint 903 — a scene reads a record with substrate

*Committed in substrate-ui.*

## scope

`scene.py` and `scenes_attachments.py` import `read_record` at their top, and no argument or answer of a function in them is `Any`.

## prerequisites

- 419 (imports `read_record` from substrate, inside the two functions)
- 900 (the settings of ruff these files come to meet)

## context_files

- `../standards/python-form.md`, rules 9 and 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/observation/scene.py`, `harness/observation/scenes_attachments.py`
- `tests/_quit_daemon.py`, `QuitDaemon.call`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every scene notes the same steps under the same labels.
- `Scene` keeps its methods, their arguments and their answers.

## artifact contract

### Files created

- none

### Files modified

- `harness/observation/scene.py`
- `harness/observation/scenes_attachments.py`

### Edits

1. **`harness/observation/scene.py`**, its imports and the two functions before `Scene`. Old:

```python
from _quit_daemon import QuitDaemon, make_repository, post_without_waiting, wait_for
from stable_names import StableNames


def parsed_stream(answer: Any) -> Any:
    text = answer.get("raw") if isinstance(answer, dict) else None
    if not isinstance(text, str) or not text.startswith(("data: ", "id: ")):
        return answer
    frames: list[Any] = []
```

New:

```python
from _quit_daemon import QuitDaemon, make_repository, post_without_waiting, wait_for
from stable_names import StableNames
from substrate import read_record

Answer = dict[str, Any] | list[Any]


def parsed_stream(answer: Answer) -> Answer:
    text = answer.get("raw") if isinstance(answer, dict) else None
    if not isinstance(text, str) or not text.startswith(("data: ", "id: ")):
        return answer
    frames: list[object] = []
```

Old:

```python
def parsed_frame(text: str) -> Any:
```

New:

```python
def parsed_frame(text: str) -> object:
```

In `Scene`. Old:

```python
    def note(self, label: str, value: Any) -> None:
```

New:

```python
    def note(self, label: str, value: object) -> None:
```

Old:

```python
        status, answer = self.daemon.call(method, path, body, timeout=timeout)
        self.seconds[label] = round(time.monotonic() - started, 3)
        answer = parsed_stream(answer)
```

New:

```python
        status, response = self.daemon.call(method, path, body, timeout=timeout)
        self.seconds[label] = round(time.monotonic() - started, 3)
        answer = parsed_stream(response)
```

Old:

```python
    def create(self, driver: str = "deterministic", **extra: Any) -> tuple[str, str]:
```

New:

```python
    def create(self, driver: str = "deterministic", **extra: object) -> tuple[str, str]:
```

The line inside `kinds`, with the blank line below it, goes:

```python
        from substrate import read_record
```

2. **`harness/observation/scenes_attachments.py`**, its imports. Old:

```python
from scene import Scene
```

New:

```python
from scene import Scene
from substrate import read_record
```

The line inside `recorded_attachments`, with the blank line below it, goes:

```python
    from substrate import read_record
```

3. The format:

```
uv run --project . ruff format harness/observation/scene.py harness/observation/scenes_attachments.py
```

### Content assertions

- `sh -c 'test "$(grep -hcE "^from substrate import read_record$" harness/observation/scene.py)" -eq 1 && ! grep -nE "^ +from " harness/observation/scene.py harness/observation/scenes_attachments.py'`
- The streams of a daemon are read as before, and an answer that is none comes back as it is:

```
PYTHONPATH=harness/observation:tests uv run --project . python -c '
from scene import parsed_stream
assert parsed_stream({"raw": "id: 3\nevent: end\ndata: {\"a\": 1}\ndata: end\n"}) == [{"event": "end"}, {"a": 1}, "end"]
assert parsed_stream({"raw": "<html>"}) == {"raw": "<html>"}
assert parsed_stream([1]) == [1]
'
```

### Command exit codes

- `uv run --project . ruff check harness/observation` returns 0
- `uv run --project . ruff format --check harness/observation` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 harness/observation/scene.py harness/observation/scenes_attachments.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/observation/scene.py harness/observation/scenes_attachments.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/test_observation_tool.py -q -p no:cacheprovider` returns 0
- `uv run --project . python harness/observation/observe.py --scene attachments --scene event_streams` returns 0

## observation contract

The last command plays the two scenes that use what changed, against a served daemon of this checkout: the attachments as the record holds them, and the event streams read as frames. `test_observation_tool.py` finds a planted change in a record's kinds.

## rules

- 9: both imports stand at the top. `observe.py` puts the folders on the path before it imports a scene.
- 16: an answer of the daemon has a name, `Answer`; what a scene notes is any value, and says so with `object`.

## done criteria

Neither file breaks a code of the standard, with no ignore.

## notes

`Any` stays inside `dict[str, Any]`: the keys of an answer are the daemon's, and a scene notes them all.

If `tests/support/` already holds the helper of the daemon, the `PYTHONPATH` of the second assertion names that folder in place of `tests`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
