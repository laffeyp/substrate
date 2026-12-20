---
id: 316
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 316 — the live events of a test are a plugin

## scope

The fixture that prints a test's events as they are recorded moves from the root `conftest.py` to `tests/support/live_events.py`, which `conftest.py` registers once the stale bytecode is gone. `tests/conftest.py` imports at its top.

## prerequisites

- 012 (changes `conftest.py`)
- 184 (the last card that changes `tests/support/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `conftest.py`, as card 012 leaves it
- `tests/conftest.py`
- `tests/support/python_home.py`
- `src/substrate/record/live.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- A test with the marker `realmodel`, and every test when `SUBSTRATE_TEST_EVENTS` is set, prints the same lines to the terminal's own stderr.
- The fixture holds for `tests/` and `research/tests/`.
- The root `conftest.py` loads nothing of `substrate` before the stale bytecode is cleared and `SUBSTRATE_HOME` is set.

## artifact contract

### Files created

- `tests/support/live_events.py`

### Files modified

- `conftest.py`
- `tests/conftest.py`

### Edits

1. **`conftest.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Clears stale bytecode, gives the run its own `SUBSTRATE_HOME` and registers the live events."""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path

import pytest

_TEST_HOME = tempfile.mkdtemp(prefix="substrate-kernel-test-home-")
os.environ["SUBSTRATE_HOME"] = _TEST_HOME


def pytest_configure(config: pytest.Config) -> None:
    sys.dont_write_bytecode = True
    sources = Path(__file__).parent / "src"
    for pycache in sources.rglob("__pycache__"):
        shutil.rmtree(pycache, ignore_errors=True)
    config.pluginmanager.import_plugin("tests.support.live_events")


@pytest.fixture(autouse=True, scope="session")
def _remove_test_substrate_home() -> Iterator[None]:
    yield
    shutil.rmtree(_TEST_HOME, ignore_errors=True)
```

2. **`tests/support/live_events.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Prints the events of a test's records as they are written, for a test with a live model."""

from __future__ import annotations

import os
import sys
import threading
import time
from collections.abc import Iterator
from pathlib import Path

import pytest

from substrate import LiveRecord, attach
from substrate.event.kinds import (
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    TRIGGER_FIRED,
)

POLL_S = 0.2


def gist_of(event: dict[str, object]) -> str:
    payload = event.get("payload")
    if not isinstance(payload, dict):
        return ""
    kind = event.get("kind")
    if kind == TRIGGER_FIRED:
        return f"{payload.get('trigger_id')} -> {payload.get('factory')}"
    if kind in (PRODUCER_STARTED, PRODUCER_COMPLETED):
        producer = payload.get("producer")
        return str(producer.get("kind")) if isinstance(producer, dict) else ""
    if kind == PRODUCER_FAILED:
        return str(payload.get("error", ""))[:200]
    told = [payload[name] for name in ("text", "error", "reason", "tool") if payload.get(name)]
    if not told and "output" in payload:
        told = [payload["output"]]
    return str(told[0]).replace("\n", " ")[:140] if told else ""


class LiveEvents:
    def __init__(self, folder: Path, test_name: str) -> None:
        self._folder = folder
        self._test_name = test_name
        self._started = time.monotonic()
        self._followers: dict[Path, LiveRecord] = {}
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._follow, daemon=True)

    def __enter__(self) -> LiveEvents:
        self._thread.start()
        return self

    def __exit__(self, *_: object) -> None:
        self._stop.set()
        self._thread.join(timeout=5)

    def _follow(self) -> None:
        while not self._stop.wait(POLL_S):
            self._print_new_events()
        self._print_new_events()

    def _print_new_events(self) -> None:
        for segment in self._folder.rglob("events-*.jsonl"):
            if segment.parent not in self._followers:
                self._followers[segment.parent] = attach(segment.parent)
        for root, follower in self._followers.items():
            for event in self._new_events(root, follower):
                self._print(
                    f"{time.monotonic() - self._started:6.1f}s {root.relative_to(self._folder)} "
                    f"#{event.get('seq')} {event.get('kind')} {gist_of(event)}"
                )

    def _new_events(self, root: Path, follower: LiveRecord) -> list[dict[str, object]]:
        try:
            return list(follower.read_new())
        except Exception as error:  # noqa: BLE001 — shown, then the next poll reads on
            self._print(f"{root.name}: read failed: {error!r}")
            return []

    def _print(self, text: str) -> None:
        print(f"[{self._test_name}] {text}", file=sys.__stderr__, flush=True)


@pytest.fixture(autouse=True)
def _live_events(request: pytest.FixtureRequest) -> Iterator[None]:
    is_live = request.node.get_closest_marker("realmodel") is not None
    if not is_live and not os.environ.get("SUBSTRATE_TEST_EVENTS"):
        yield
        return
    with LiveEvents(request.getfixturevalue("tmp_path"), request.node.name):
        yield
```

3. **`tests/conftest.py`**. Old:

```python
import pytest

import substrate

os.environ
```

New:

```python
import pytest

import substrate
from tests.support.python_home import release_bundle_home

os.environ
```

Old:

```python
def released(monkeypatch: pytest.MonkeyPatch) -> None:
    from tests.support.python_home import release_bundle_home

    release_bundle_home(monkeypatch)
```

New:

```python
def released(monkeypatch: pytest.MonkeyPatch) -> None:
    release_bundle_home(monkeypatch)
```

4. The format: `uv run --locked --extra dev --python 3.12 ruff format conftest.py tests/conftest.py tests/support/live_events.py`.

### Content assertions

- `sh -c '! grep -nE "substrate\.|_follow_records" conftest.py'`
- The events of a run are printed when they are asked for, in both folders of tests, and not otherwise:

```sh
uv run --locked --extra dev --python 3.12 python - <<'PY'
import os
import re
import subprocess

command = ["uv", "run", "--locked", "--extra", "dev", "--python", "3.12", "pytest"]
for enabled in (True, False):
    environment = dict(os.environ)
    environment.pop("SUBSTRATE_TEST_EVENTS", None)
    if enabled:
        environment["SUBSTRATE_TEST_EVENTS"] = "1"
    result = subprocess.run(
        [*command, "-s", "-q", "tests/topology/test_declaration_state_shared.py"],
        env=environment, capture_output=True, text=True,
    )
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    if enabled:
        assert re.search(
            r"\[test_state_body_is_shared_across_firings_within_one_run\].*#0 substrate.RunStarted",
            output,
        ), output
    else:
        assert "substrate.RunStarted" not in output, output

plan = subprocess.run(
    [*command, "--setup-plan", "-q", "research/tests/assay/test_assay_stats.py"],
    capture_output=True, text=True,
)
assert plan.returncode == 0, plan.stdout + plan.stderr
assert "_live_events" in plan.stdout, plan.stdout
PY
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check conftest.py tests/conftest.py tests/support/live_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,PT011 conftest.py tests/conftest.py tests/support/live_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check conftest.py tests/conftest.py tests/support/live_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_declaration_state_shared.py tests/substrate_command_line/test_python_home.py tests/test_structure.py` returns 0

## observation contract

The second assertion runs a test with the events on and reads its first line, `#0 substrate.RunStarted`, under the test's name.

## rules

- 9: no import is inside a function. `conftest.py` waited with one, because what it imports must not be loaded from old bytecode; pytest's `import_plugin` is called at that moment instead.
- 10: the module serves the tests of every folder, so it is in `tests/support/`, named for what it holds.
- 15: the followers, the stop and the thread are one object's state, and a `with` ends it. A function held them in a closure and took four arguments.
- 16: a follower is a `LiveRecord`, where the dict held `object` and the call carried a `type: ignore`.
- 20: the thread has an owner that stops it and waits for it.

## done criteria

`conftest.py` prepares the environment and does nothing else, and `PLC0415` finds nothing in either file.

## notes

E5 correction, 2026-12-20: `grep -q` closed the setup-plan pipe early, causing pytest's BrokenPipeError while hiding its nonzero exit behind grep's success. Both output assertions now capture complete subprocess output, require pytest exit 0 and only then inspect it. The positive and negative live-event cases and the research fixture check are unchanged.

`config.pluginmanager.import_plugin` is pytest's documented way to load a plugin by its name. A probe of three small files, with `--import-mode=importlib` and `pythonpath = ["."]` as here, showed that an autouse fixture of a plugin registered in `pytest_configure` holds for the tests.

`tests/conftest.py` imports `substrate` at its top, as it did. When `tests` is among the folders pytest is given, it loads that file before `pytest_configure` runs, so in those runs `substrate` is loaded before the bytecode is cleared, today as after this card.

`conftest.py` and `tests/conftest.py` are listed under `closing` in `CHUNKS.md`, which says they change by command alone. The code for the import stands in them, so they change here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One fixture moves, with one import of the file beside it; one concept.
