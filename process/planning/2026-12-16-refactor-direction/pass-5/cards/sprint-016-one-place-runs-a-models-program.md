---
id: 016
status: pending
phase: 5
pass_kind: functional
---

# Sprint 016 — one place runs a model's program and ends it

## scope

In `src/substrate_language_models/command_line/responder.py` one context manager starts the program, and ends its whole group when the call fails, is cancelled or runs out of time. Both ways of reading a reply, the stream and the printed text, use it, and each task the stream starts is ended before the call returns.

## prerequisites

- 014 (moves the module)
- 015 (types the items the parsers yield)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_language_models/command_line/responder.py`
- `src/substrate_language_models/command_line/stream_parsers.py`, as card 015 leaves it
- the tests under `tests/substrate_language_models/command_line/`

## signal contract

### Emits

- none — behavior-preserving, but for one fault mended: a call whose program writes without end fails at its limit, where today it hangs (see the notes)

### Consumes

- the files under `context_files`

### Invariants

- The constructor, `at`, `astream`, `arespond`, `respond`, `_call` and the properties keep their signatures; two tests of substrate-ui call `_call`.
- The program gets the same arguments, standard input, folder and environment, and a session of its own.
- The text of every error stays.
- A stream ends at its time limit, counted from the start of the call, also while lines stand ready to be read.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_language_models/command_line/responder.py`
- `tests/substrate_language_models/command_line/test_stream_parsers.py`

### Edits

**`src/substrate_language_models/command_line/responder.py`**. Line numbers are those of the file at `de6c351f`, where it is `src/substrate/models/command_line/responder.py`; card 014 does not change its text.

Lines 5–17. Old:

```python
from __future__ import annotations

import asyncio
import errno
import os
import shutil
import signal
from collections.abc import AsyncIterator, Awaitable
from pathlib import Path
from typing import Any

from ..model_call import ModelRequest, ModelResponse, ModelUsage, joined_prompt
from .stream_parsers import STREAM_FORMATS, StreamReply, parser_for
```

New:

```python
from __future__ import annotations

import asyncio
import errno
import os
import shutil
import signal
from asyncio.subprocess import PIPE, Process
from collections import deque
from collections.abc import AsyncIterator, Awaitable
from contextlib import asynccontextmanager, suppress
from pathlib import Path

from ..model_call import ModelRequest, ModelResponse, ModelUsage, joined_prompt
from .stream_parsers import STREAM_FORMATS, StreamItem, StreamReply, parser_for

_LONGEST_LINE_BYTES = 16 * 1024 * 1024
_LINES_KEPT_FOR_AN_ERROR = 5
_LONGEST_ERROR = 300
```

Lines 95–243, from `def _call` to the end of `arespond`. New:

```python
    def _call(self, prompt: str, system: str) -> tuple[list[str], str]:
        base = [*self._command, *self._stream_flags]
        if self._system_flag is not None:
            return [*base, *self._system_flag, system], prompt
        return base, joined_prompt(system, prompt)

    @asynccontextmanager
    async def _running(self, argv: list[str]) -> AsyncIterator[Process]:
        process = await asyncio.create_subprocess_exec(
            *self._spawnable(argv),
            stdin=PIPE,
            stdout=PIPE,
            stderr=PIPE,
            cwd=self._cwd,
            env=self._subprocess_env(),
            start_new_session=True,
            limit=_LONGEST_LINE_BYTES,
        )
        try:
            yield process
        except TimeoutError as error:
            await _kill_group(process)
            raise RuntimeError(
                f"CommandLineResponder({self.name}) timed out after {self._timeout}s"
            ) from error
        except BaseException:
            await _kill_group(process)
            raise

    def _refuse_failed(self, process: Process, said: str) -> None:
        if process.returncode != 0:
            raise RuntimeError(
                f"CommandLineResponder({self.name}) exit {process.returncode}: "
                f"{said.strip()[:_LONGEST_ERROR]}"
            )

    async def astream(self, prompt: str, *, system: str = "") -> AsyncIterator[StreamItem]:
        if self._stream_format is None:
            raise RuntimeError(f"CommandLineResponder({self.name}) has no stream format")
        parser = parser_for(self._stream_format)
        argv, stdin_text = self._call(prompt, system)
        given = stdin_text.encode()
        last_lines: deque[str] = deque(maxlen=_LINES_KEPT_FOR_AN_ERROR)
        async with self._running(argv) as process:
            if process.stdin is None or process.stdout is None or process.stderr is None:
                raise RuntimeError(f"CommandLineResponder({self.name}) has no pipes")
            deadline = self._deadline()
            feeding = asyncio.create_task(_feed(process.stdin, given))
            complaint = asyncio.create_task(process.stderr.read())
            try:
                while raw := await _within(deadline, process.stdout.readline()):
                    line = _decoded(raw)
                    last_lines.append(line.strip())
                    for item in parser.feed(line):
                        yield item
                await _within(deadline, process.wait())
                complained = _decoded(await _within(deadline, complaint)).strip()
            finally:
                await _end(feeding, complaint)
        self._refuse_failed(process, complained or " ".join(last_lines))
        if not parser.final_text:
            raise RuntimeError(f"CommandLineResponder({self.name}) produced no reply in its stream")
        yield StreamReply(parser.final_text)

    def _deadline(self) -> float | None:
        if self._timeout is None:
            return None
        return asyncio.get_running_loop().time() + self._timeout

    async def arespond(self, prompt: str, *, system: str = "") -> str:
        if self._stream_format is None:
            return await self._printed_reply(prompt, system)
        async for item in self.astream(prompt, system=system):
            if isinstance(item, StreamReply):
                return item.text
        raise RuntimeError(f"CommandLineResponder({self.name}) produced no reply in its stream")

    async def _printed_reply(self, prompt: str, system: str) -> str:
        argv, stdin_text = self._call(prompt, system)
        given = stdin_text.encode()
        async with self._running(argv) as process:
            async with asyncio.timeout(self._timeout):
                stdout, stderr = await process.communicate(given)
        self._refuse_failed(process, _decoded(stderr or stdout))
        reply = _decoded(stdout).strip()
        if not reply:
            raise RuntimeError(f"CommandLineResponder({self.name}) produced no output")
        return reply
```

The end of the file, after `respond`. New, added:

```python


def _decoded(output: bytes) -> str:
    return output.decode("utf-8", "replace")


async def _within[T](deadline: float | None, awaitable: Awaitable[T]) -> T:
    left = None if deadline is None else deadline - asyncio.get_running_loop().time()
    return await asyncio.wait_for(awaitable, left)


async def _feed(pipe: asyncio.StreamWriter, given: bytes) -> None:
    try:
        with suppress(BrokenPipeError, ConnectionResetError):
            pipe.write(given)
            await pipe.drain()
    finally:
        pipe.close()


async def _end(*tasks: asyncio.Task[None] | asyncio.Task[bytes]) -> None:
    for task in tasks:
        task.cancel()
    results = await asyncio.gather(*tasks, return_exceptions=True)
    errors = [
        result
        for result in results
        if isinstance(result, BaseException) and not isinstance(result, asyncio.CancelledError)
    ]
    if len(errors) == 1:
        raise errors[0]
    if errors:
        raise BaseExceptionGroup("Command-line stream tasks failed", errors)


async def _kill_group(process: Process) -> None:
    with suppress(ProcessLookupError, PermissionError):
        os.killpg(process.pid, signal.SIGKILL)
    await process.communicate()
```

**`tests/substrate_language_models/command_line/test_stream_parsers.py`**, line 195 at `de6c351f`; card 014 changes only the imports of the file. Old:

```python
def test_a_streaming_call_that_finishes_inside_its_timeout_still_replies() -> None:
```

New:

```python
_TALKS = """
import json
said = {"type": "item.completed", "item": {"type": "agent_message", "text": "more"}}
while True:
    print(json.dumps(said))
"""


async def test_a_program_that_writes_faster_than_it_is_read_times_out() -> None:
    cli = CommandLineResponder(
        [sys.executable, "-c", _TALKS], name="talker", timeout=0.5, stream_format=CODEX_JSON
    )

    async with asyncio.timeout(5):
        with pytest.raises(RuntimeError, match="talker.*timed out after 0.5s"):
            async for _ in cli.astream("anything"):
                await asyncio.sleep(0.001)


async def test_a_streaming_call_reports_an_unexpected_input_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def fail_drain(pipe: asyncio.StreamWriter) -> None:
        raise OSError("cannot feed the program")

    monkeypatch.setattr(asyncio.StreamWriter, "drain", fail_drain)
    cli = CommandLineResponder(
        [sys.executable, "-c", REPLAY, str(FIXTURES / "codex.jsonl")],
        name="replay",
        timeout=5,
        stream_format=CODEX_JSON,
    )

    with pytest.raises(OSError, match="cannot feed the program"):
        await cli.arespond("anything")


def test_a_streaming_call_that_finishes_inside_its_timeout_still_replies() -> None:
```

### Content assertions

- `sh -c 'test "$(grep -c "create_subprocess_exec" src/substrate_language_models/command_line/responder.py)" -eq 1'`
- `sh -c 'test "$(grep -c "killpg" src/substrate_language_models/command_line/responder.py)" -eq 1'`
- `sh -c '! grep -n "ensure_future\|_reply_from_stream\|Any" src/substrate_language_models/command_line/responder.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_language_models/command_line/responder.py tests/substrate_language_models/command_line/test_stream_parsers.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001,BLE001,RUF006 src/substrate_language_models/command_line/responder.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_language_models/command_line/responder.py tests/substrate_language_models/command_line/test_stream_parsers.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_language_models/command_line/responder.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_language_models/command_line tests/substrate_language_models/test_respond_seam.py tests/substrate_language_models/test_system_channel_requests.py tests/test_structure.py` returns 0

## observation contract

The tests run real programs. A cancelled call leaves neither the program nor its child; a call that hangs, or never reads its prompt, ends in half a second with the text `timed out after 0.5s` and leaves no task; one whose program writes without end, faster than the caller reads, ends at the same limit with the same text; a prompt of two million characters arrives whole.

## rules

- 12: `joined_prompt` joins the system text and the prompt. The start of the program, its end and the check of its exit code were each written twice and are written once.
- 14: `astream` reads a stream, `_printed_reply` reads printed text, and `arespond` chooses.
- 19: what is started is ended by a `with`. The time limit keeps its cause.
- 20: the two tasks belong to `astream`, which ends them and waits for them. A cancellation is passed on after the group is killed.

## done criteria

The program is started in one place and killed in one place.

## notes

`_within` is the function of that name inside `astream` today, with a type. It waits for one read with the time that is left, and no `yield` stands in it, so the limit can cancel only the read and not the code that consumes the stream. It must be `asyncio.wait_for`, which raises when no time is left although the line is there. `asyncio.timeout_at` cancels only a wait that suspends, so a stream that always has a line ready would run past its limit.

`_kill_group` ends with `process.communicate()`, which reads what is left in the pipes. The code of today ends with `process.wait()`. When a program has written more than the reader takes in, its pipe is paused, and `wait()` then never returns, although the program is dead; the Python documentation warns of it under `Process.wait`. So today such a call hangs at its limit in place of failing, and this card mends that too.

The new test needs both. Run in the writer's scratch folder on this card's code, it ends after 0.51 s. With `timeout_at` in place of `wait_for`, or `wait()` in place of `communicate()`, it fails after its own five seconds.

A probe of this shape in the writer's scratch folder showed that closing the stream early, the time limit and a cancellation each kill the group, pass on the right error and leave no task behind.

`_reply_from_stream` goes: nothing in either repository calls it.

Build correction, 2026-12-20 (E5): `_end` waits for every owned task but suppresses only cancellation. The original card discarded unexpected input-task failures that the existing responder propagated. One failure is raised unchanged; simultaneous failures are retained together. The added test plants an error at the standard-library pipe boundary and checks the public responder call.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
