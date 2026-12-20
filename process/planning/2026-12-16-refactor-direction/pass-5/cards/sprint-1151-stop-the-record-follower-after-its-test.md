---
id: 1151
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1151 — stop the record follower after its test

## scope

Give the follower in `tests/record/test_record_runs.py` a subprocess owner that stops and waits for it on success and failure. Keep the public `follow()` call, all three run operations and statuses, the ordered sequence comparison, and the five-second observation bound. This repairs the worker leak found by card 339; it changes no library behavior.

## prerequisites

- 338, with 331 and 332 built. Run before 339.
- Source state: `pass5-h` at `e1bde6452573c328ed9028863f49e5a60ab6d675`, clean after restoring 339.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/record/test_record_runs.py`
- `src/substrate/record/live.py`
- `tests/support/pause_resume.py`
- `tests/record/test_record_sources_agree.py`
- `tests/record/opened_segments.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

The files under `context_files`.

### Invariants

- The follower attaches before the first run and calls public `follow()` continuously across pause, finalisation and resume.
- Every original run call, input and status assertion stays. The full ordered sequence-number list is compared with `read_record(root)`.
- The observation gets five seconds after the final run. Startup has a separate five-second handshake bound.
- No follower survives the test, including assertion, runtime-error and cancellation paths.
- Card 332's `len(opened) == 1` remains unchanged. No segment-root filter or library API change.

## artifact contract

### Files created

none

### Files modified

- `tests/record/test_record_runs.py`

### Edits

1. Replace this import block (lines 7–15):

```python
import asyncio
import threading
import time
from pathlib import Path
from typing import Any

import pytest

from substrate.record.live import attach
```

with:

```python
import asyncio
import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

import pytest

```

2. Immediately after `from tests.support.pause_resume import ApprovalGranted, pause_resume_topology`, add:

```python


FOLLOW_RECORD = """
import sys
from substrate.record.live import attach

follower = attach(sys.argv[1], poll_ms=1)
print("ready", flush=True)
for frame in follower.follow():
    print(frame["seq"], flush=True)
"""


@asynccontextmanager
async def following_record(root: Path) -> AsyncIterator[asyncio.subprocess.Process]:
    process = await asyncio.create_subprocess_exec(
        sys.executable, "-u", "-c", FOLLOW_RECORD, str(root), stdout=asyncio.subprocess.PIPE
    )
    try:
        assert process.stdout is not None
        async with asyncio.timeout(5.0):
            assert await process.stdout.readline() == b"ready\n"
        yield process
    finally:
        if process.returncode is None:
            process.kill()
        waiter = asyncio.create_task(process.wait())
        cancellation = None
        while not waiter.done():
            try:
                await asyncio.shield(waiter)
            except asyncio.CancelledError as error:
                cancellation = error
        waiter.result()
        if cancellation is not None:
            raise cancellation
```

3. Replace the existing test body, lines 25–49, exactly:

```python
    root = tmp_path / "rec"
    received: list[dict[str, Any]] = []
    follower = attach(root, poll_ms=1)
    thread = threading.Thread(
        target=lambda: [received.append(env) for env in follower.follow()], daemon=True
    )
    thread.start()

    paused = await Runtime(root, persistent=True).run(pause_resume_topology)
    assert paused.status == "paused"
    finished = await Runtime(root, persistent=True).resume(
        pause_resume_topology, resume_event=ApprovalGranted(approved=True)
    )
    assert finished.status == "finalised"
    again = await Runtime(root, persistent=True).resume(
        pause_resume_topology, resume_event=ApprovalGranted(approved=True)
    )
    assert again.status == "finalised"

    expected = [env["seq"] for env in read_record(root)]
    deadline = time.monotonic() + 5.0
    while len(received) < len(expected) and thread.is_alive() and time.monotonic() < deadline:
        await asyncio.sleep(0.01)

    assert [env["seq"] for env in received] == expected
```

with:

```python
    root = tmp_path / "rec"
    received: list[int] = []
    async with following_record(root) as process:
        paused = await Runtime(root, persistent=True).run(pause_resume_topology)
        assert paused.status == "paused"
        finished = await Runtime(root, persistent=True).resume(
            pause_resume_topology, resume_event=ApprovalGranted(approved=True)
        )
        assert finished.status == "finalised"
        again = await Runtime(root, persistent=True).resume(
            pause_resume_topology, resume_event=ApprovalGranted(approved=True)
        )
        assert again.status == "finalised"

        expected = [env["seq"] for env in read_record(root)]
        assert process.stdout is not None
        async with asyncio.timeout(5.0):
            while len(received) < len(expected):
                line = await process.stdout.readline()
                assert line, "record follower exited before receiving every frame"
                received.append(int(line))

    assert process.returncode is not None
    received.extend(int(line) for line in (await process.stdout.read()).splitlines())
    assert received == expected
```

4. Append this test. It raises while the actual follower is polling an empty record, where `until` cannot stop a thread:

```python


@pytest.mark.asyncio
@pytest.mark.parametrize("failure", [AssertionError, RuntimeError, asyncio.CancelledError])
async def test_a_record_follower_is_stopped_when_its_owner_raises(
    tmp_path: Path, failure: type[BaseException]
) -> None:
    with pytest.raises(failure, match="owner stopped"):
        async with following_record(tmp_path / "rec") as process:
            assert process.returncode is None
            raise failure("owner stopped")

    assert process.returncode is not None
```

5. Append a case that cancels the owner while cleanup itself is waiting. The test controls only the external process wait boundary, releases it in `finally`, and awaits the owner it creates:

```python


@pytest.mark.asyncio
async def test_cancellation_waits_for_the_record_follower_to_exit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    waiting = asyncio.Event()
    release = asyncio.Event()
    owned: list[asyncio.subprocess.Process] = []

    async def owner() -> None:
        async with following_record(tmp_path / "rec") as process:
            owned.append(process)
            wait = process.wait

            async def held_wait() -> int:
                waiting.set()
                await release.wait()
                return await wait()

            monkeypatch.setattr(process, "wait", held_wait)

    task = asyncio.create_task(owner())
    cancelled = False
    try:
        async with asyncio.timeout(5.0):
            await waiting.wait()
        task.cancel()
        await asyncio.sleep(0)
        assert not task.done()
    finally:
        release.set()
        try:
            await task
        except asyncio.CancelledError:
            cancelled = True
    assert cancelled
    assert owned[0].returncode is not None
```

### Content assertions

After formatting below, run this command; expected exit 0:

```sh
uv run --locked --extra dev --python 3.12 python -c 'from pathlib import Path; text = Path("tests/record/test_record_runs.py").read_text(); assert "for frame in follower.follow():" in text; assert "process.kill()" in text; assert "waiter = asyncio.create_task(process.wait())" in text; assert "await asyncio.shield(waiter)" in text; assert "assert received == expected" in text'
```

### Command exit codes

Run from the substrate worktree in this order. Every command must exit 0. Stop and restore on failure under E4; do not adjust assertions or the library.

```sh
uv run --locked --extra dev --python 3.12 ruff format tests/record/test_record_runs.py
```

Run the content assertion above, then:

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/record/test_record_runs.py
uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/record/test_record_runs.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_record_runs.py
uv run --locked --extra dev --python 3.12 pytest tests/record/test_record_runs.py tests/record/test_record_sources_agree.py
uv run --locked --extra dev --python 3.12 pytest tests/record tests/test_structure.py
git diff --check
git add tests/record/test_record_runs.py
git -c core.hooksPath=.githooks commit -m "pass 5, card 1151: stop the record follower after its test"
```

The first pytest invocation runs the follower before the one-read assertion in one process. The second covers the shared-process failure found by 339 and the finished module's structure gate. No full pass suite is required here. No source module changes, so C8 requires no separate mypy command; the normal commit hook still runs every gate it names and must pass.

## observation contract

The original follower test must pass with all original statuses and exact sequence order. The three body-error cases and the cancellation-during-wait case must pass, and `process.returncode` must be set after scope exit. The unchanged source-agreement test must still observe exactly one segment open. No UI, screenshots or new runtime signals.

## done criteria

The existing follower coverage passes and its worker has exited before the next test starts, on success and failure. All commands and the normal commit hook pass.

## notes

Independent review found that a bare cleanup wait could be cancelled before process exit was observed. The supervisor corrected it to retain and shield the wait task until completion, then propagate cancellation, and added the actual `Task.cancel` case above. Every task the test creates is awaited on its error paths too.

Direction 29 repairs the demonstrated test-worker fault; standard 20 requires ownership and cleanup. `follow(until=...)` checks its predicate only after a frame, so it cannot guarantee cleanup after a failure leaves no more frames. The subprocess retains the existing public behavior and uses Python's `asyncio.create_subprocess_exec`, stream reader, timeout, process kill and wait. The child writes only sequence numbers; the parent alone owns the collected list. Stderr is inherited so child errors remain visible. The pipe holds this small fixed topology's sequence numbers, not full frames. The trailing drain preserves detection of already-emitted extra numbers. No new class or dataclass, no product API change and no weakened read-count assertion.

## self-review checklist

- [x] Scope is concrete and bounded: one test worker's lifetime.
- [x] Context files cover the existing test and its interfaces.
- [x] Signal contract adds no tags.
- [x] Artifact assertions and commands pass only on exit 0.
- [x] Observation checks cover success, errors and cancellation during idle polling.
- [x] One source file, one concept; no original test is removed or skipped.
