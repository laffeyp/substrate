---
id: 986
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 986 — the shared helpers of the app's tests say what they take

*Committed in substrate-ui.*

## scope

No function of `tests/support/` or of `tests/command_line/session_records.py` takes or gives an `Any`. Six helpers get the type their code settles. `tests/support/model_call_stubs.py`, which no file imports, goes.

## prerequisites

- 407, 408, 442, 453, 468, 618 (change what these helpers import and replace)
- 941, 948 (the places of the files)
- 961, 962, 965, 971, 972 (change their imports, annotations and descriptions)

## context_files

- `../standards/python-form.md`, rules 11 and 16
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-backend.md`
- `tests/support/quit_daemon.py`, `tests/support/quit_lock_holder.py`, `tests/support/registry_build.py`, `tests/support/sandbox.py`, `tests/support/slow_predicate.py`, `tests/support/turn_threads.py`, `tests/command_line/session_records.py`
- `topologies/session/turn_execution/dispatcher.py`, `turn_sync`
- `../substrate/src/substrate_language_models/model_call.py`, `Responder`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every helper keeps its name and its arguments.
- pytest collects the same tests, by name and by case.

## artifact contract

### Files created

- none

### Files modified

- the seven files under `context_files`
- `tests/support/model_call_stubs.py` goes

### Edits

1. **`tests/support/quit_daemon.py`**, the function `wait_for`, whole. New:

```python
def wait_for[Found](condition: Callable[[], Found], what: str, seconds: float = 60.0) -> Found:
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        value = condition()
        if value:
            return value
        time.sleep(0.05)
    raise AssertionError(f"never happened: {what}")
```

2. **`tests/support/quit_lock_holder.py`**, as card 618 leaves it. The line goes:

```python
from typing import Any
```

Old:

```python
captured: dict[str, Any] = {}
```

New:

```python
captured: dict[str, app_state.App] = {}
```

The function `make_and_capture`, whole. New:

```python
def make_and_capture(self: app_state.App, *arguments: object, **keywords: object) -> None:
    make_app(self, *arguments, **keywords)
    captured["app"] = self
```

3. **`tests/support/registry_build.py`**. With its imports, new:

```python
from substrate_language_models.model_call import Responder
```

In the head of `build_registry`, `responder: Any` becomes `responder: Responder`. In the head of `run_turn`, what it gives, `-> Any:`, becomes:

```python
) -> tuple[SessionManifest, Path]:
```

4. **`tests/support/sandbox.py`**. With its imports, new:

```python
from urllib.request import Request
```

The function `_jail`, whole. New:

```python
def _jail(root: Path, path: str) -> Path:
    resolved = (root / path).resolve()
    root_resolved = root.resolve()
    if resolved == root_resolved:
        return resolved
    if not str(resolved).startswith(str(root_resolved) + os.sep):
        raise PathEscapeError(f"path {resolved!r} escapes sandbox workspace {root_resolved!r}")
    return resolved
```

In `stub_urlopen`, the function `_stub`, whole. New:

```python
    def _stub(request: str | Request, *_args: object, **_kwargs: object) -> _Response:
        url = request if isinstance(request, str) else request.full_url
        return _Response(handler(url))
```

5. **`tests/support/slow_predicate.py`**, as card 442 leaves it. Old:

```python
from substrate import Predicate, Topology
```

New:

```python
from substrate import Ctx, Predicate, Topology
```

In `slow_the_tool_result_predicates`. Old:

```python
    def slowed(context: Any) -> bool:
```

New:

```python
    def slowed(context: Ctx[Any]) -> bool:
```

6. **`tests/support/turn_threads.py`**. The line goes:

```python
from typing import Any
```

The head of `run_after_action`, whatever its arguments say by then. New:

```python
    def run_after_action(*arguments: object, **keywords: object) -> object:
```

7. **`tests/command_line/session_records.py`**. With its imports, new:

```python
from typing import Protocol

from substrate_language_models.model_call import Responder
```

Above `run_turn`, new:

```python
class NamedResponder(Responder, Protocol):
    name: str


```

In the head of `run_turn`, `driver: Any` becomes `driver: NamedResponder`.

8. The file nobody imports, the imports left over, the format:

```
git rm -q tests/support/model_call_stubs.py
FILES="tests/support/quit_daemon.py tests/support/quit_lock_holder.py tests/support/registry_build.py tests/support/sandbox.py tests/support/slow_predicate.py tests/support/turn_threads.py tests/command_line/session_records.py"
uv run --project . ruff check --select F401 --fix --quiet $(echo $FILES)
uv run --project . ruff format $(echo $FILES)
```

### Content assertions

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,S110,F401,F811,F821 tests/support tests/command_line` returns 0
- `sh -c '! git grep -n "model_call_stubs" -- "*.py" "*.ts" scripts/checks ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `grep -q 'def wait_for\[Found\]' tests/support/quit_daemon.py`
- The jail lets a path inside through and stops one outside:

```
uv run --project . python -c '
import sys, tempfile
from pathlib import Path
sys.path[:0] = [".", "tests"]
from support.sandbox import PathEscapeError, _jail
root = Path(tempfile.mkdtemp())
assert _jail(root, "a/b.txt") == root.resolve() / "a/b.txt"
assert _jail(root, ".") == root.resolve()
for outside in ("../x", "/etc/passwd"):
    try:
        _jail(root, outside)
    except PathEscapeError:
        continue
    raise SystemExit(outside)
'
```

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `uv run --project . python -m pytest tests/command_line tests/topologies/session/session_inputs tests/topologies/session/turn_execution tests/backend/application_services/test_quit_stops_runs.py tests/backend/test_second_daemon_refused.py tests/harness/test_observation_tool.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_quit_stops_runs.py` starts the lock holder as a process of its own, and the observation tool uses `QuitDaemon`.

## rules

- 11: code nobody uses is deleted.
- 12: `Responder` of `substrate_language_models` says already what a driver does. `NamedResponder` adds the one attribute `run_turn` reads.
- 16: a wait gives back what its condition gave, and the type says so.

## done criteria

Ruff finds no `Any` in the head of a function under `tests/support/`.

## notes

`_jail` made a `str` of its argument, and every caller gives a `str`: the field `path` or `root` of a tool's arguments.

`model_call_stubs.py` held `Raises`, `Says` and `drain`. `git grep` finds no importer at `c8944615`, and no card of this pass adds one.

The other heads that had an `Any` here take arguments only to hand them on, and card 971 made those `object`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One kind of change, the `Any` of the shared helpers: one concept.
