---
id: 1012
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1012 — a stand-in of the session tests is written once

*Committed in substrate-ui.*

## scope

Each stand-in that two test files of the session write again stands once: the driver that keeps its prompts, which a test of the command line writes again too, the driver that streams a script as Ollama does, the driver whose long replies fill a window, and the stand-in for the runs of an application.

## prerequisites

- 408, 453, 604, 607 (the names the tests import, and the signature of `start`)
- 511, 578 (change `test_dellm.py` and `test_handoff_verb.py`)
- 941–957 (the places of the files)
- 961, 962, 965, 966, 969, 971 (change the files)
- 986–1005 (may change `tests/support/session_turns.py`)

## context_files

- `../standards/python-form.md`, rules 7, 12, 15 and 21
- `../sdd-kit-3/AGENTS.md`
- `tests/support/session_turns.py`
- `tests/topologies/session/prompt_assembly/test_prompt_built_once.py`, `test_reminder_line_and_session_changed.py`, `test_guidance_mid_session.py`, `test_length_tone_controls.py`, `test_history_by_reference.py`, `test_prompt_window.py`, `model_skills/test_dellm.py`
- `tests/command_line/test_handoff_verb.py`
- `tests/topologies/session/test_native_streaming_frames.py`, `tests/topologies/session/model_drivers/test_respond_streaming_frames.py`
- `tests/topologies/session/session_tools/test_run_topology.py`, `test_sandboxed_tool_spawn_real_model.py`
- `topologies/session/session_tools/run_topology.py`, `ApplicationStarter`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name, and each keeps its assertions.
- `Capture()` with no replies answers "ok" to every call, as it does.
- A driver sends the same pieces in the same order, with the same wait between them.

## artifact contract

### Files created

- `tests/support/scripted_ollama.py`
- `tests/topologies/session/prompt_assembly/long_session.py`
- `tests/topologies/session/session_tools/stub_runs.py`

### Files modified

- `tests/support/session_turns.py`
- the twelve test files under `context_files`

### Edits

Run from the root of the repository. The names of the tests, before anything changes:

```
uv run --project . python -m pytest tests/topologies/session tests/command_line/test_handoff_verb.py --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-1012.txt"
test -s "${TMPDIR:-/tmp}/tests-before-1012.txt"
```

1. **`tests/support/session_turns.py`**, the class `Capture`, whole. New:

```python
class Capture:
    name = "capture"
    respond = plain_respond_to

    def __init__(self, replies: Sequence[str] = ()) -> None:
        self.calls: list[tuple[str, str]] = []
        self._replies = list(replies)

    @property
    def prompts(self) -> list[str]:
        return [prompt for prompt, _system in self.calls]

    def _reply(self, prompt: str) -> str:
        self.calls.append((prompt, ""))
        return self._replies.pop(0) if self._replies else "ok"
```

With its imports, new:

```python
from collections.abc import Sequence
```

2. **`test_prompt_built_once.py`** and **`test_reminder_line_and_session_changed.py`**. The class `Capture` goes from each, and the import of `plain_respond_to`. With the imports of each, new:

```python
from support.session_turns import Capture
```

3. **`test_guidance_mid_session.py`**, **`test_length_tone_controls.py`**, **`model_skills/test_dellm.py`** and **`tests/command_line/test_handoff_verb.py`**. The class `Capture` goes from each. With the imports of each, the same new line, joined to the line of `support.session_turns` where the file has one. `Capture()` in their tests stays as it is.

4. **`tests/topologies/session/prompt_assembly/long_session.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A session whose messages and replies outgrow a window of 8,192 tokens in twenty turns."""

from __future__ import annotations

import asyncio
from pathlib import Path

from substrate import Initial, Runtime
from substrate_testing.responders import plain_respond_to
from support.session_build import session_config
from topologies.session.events import UserMessage
from topologies.session.session_inputs.input_producer import SESSION_INPUT
from topologies.session.topology import SessionTopology

TURNS = 20


class LongReplies:
    name = "echo"
    respond = plain_respond_to

    def _reply(self, prompt: str) -> str:
        return "a reply " + "word " * 200


def run_long_session(root: Path) -> None:
    for turn in range(TURNS):
        message = UserMessage(
            text=f"turn {turn} " + "word " * 100,
            turn_index=turn,
            assembled_prompt="",
            slash_source="chat",
        )
        topology = SessionTopology(
            config=session_config(
                driver=LongReplies(),
                driver_name="echo",
                driver_context_tokens=8_192,
                seed="SEED",
                tools={},
                session_id="s_long",
                workspace_path=str(root.parent),
                first_turn_user_message=message if turn == 0 else None,
            )
        )
        runtime = Runtime(root, persistent=True)
        if turn == 0:
            asyncio.run(runtime.run(topology, name="session"))
        else:
            asyncio.run(runtime.resume_with(topology, Initial(SESSION_INPUT, message)))
```

5. **`test_history_by_reference.py`**. `_Echo` and `_session` go. Old:

```python
    _session(root, 20)
```

New:

```python
    run_long_session(root)
```

With its imports, new:

```python
from long_session import run_long_session
```

6. **`test_prompt_window.py`**. `_Echo` goes. In `test_a_session_that_overflows_records_the_compaction`, everything from `for i in range(20):` to the line above `compactions = ` gives way to one line:

```python
    run_long_session(root)
```

With its imports, the same new line as in step 5.

7. **`tests/support/scripted_ollama.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""An Ollama driver that streams written chunks, one script for each call, and asks no server."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Mapping, Sequence

from substrate_language_models.ollama.responder import OllamaResponder

type Script = Sequence[Mapping[str, object]]

SECONDS_BETWEEN_CHUNKS = 0.02


class ScriptedOllama(OllamaResponder):
    def __init__(self, name: str, scripts: Sequence[Script]) -> None:
        super().__init__(name, think=True)
        self.calls: list[tuple[list[dict[str, object]] | None, str, tuple[str, ...]]] = []
        self._scripts = scripts

    def vision_capable(self) -> bool:
        return False

    async def astream_chat(
        self,
        prompt: str,
        tools: list[dict[str, object]] | None = None,
        system: str = "",
        images: tuple[str, ...] = (),
    ) -> AsyncIterator[dict[str, object]]:
        script = self._scripts[len(self.calls)]
        self.calls.append((tools, system, images))
        for chunk in script:
            await asyncio.sleep(SECONDS_BETWEEN_CHUNKS)
            yield dict(chunk)
```

8. **`test_native_streaming_frames.py`**. The class `_ScriptedOllama` goes. In `_run`. Old:

```python
    driver = _ScriptedOllama()
```

New:

```python
    driver = ScriptedOllama("scripted-stream", [CALL_1, CALL_2])
```

Old:

```python
    assert driver.calls == 2
```

New:

```python
    assert len(driver.calls) == 2
```

With its imports, new:

```python
from support.scripted_ollama import ScriptedOllama
```

9. **`test_respond_streaming_frames.py`**. The class `_ScriptedOllama` gives way to the count of the calls that do not stream, which this file alone asks for. New:

```python
class _CountsBlockingCalls(ScriptedOllama):
    def __init__(self, name: str, scripts: Sequence[Script]) -> None:
        super().__init__(name, scripts)
        self.blocking_calls = 0

    async def respond(self, request: ModelRequest) -> ModelResponse:
        self.blocking_calls += 1
        return await super().respond(request)
```

In `test_a_plain_respond_turn_streams_frames_before_its_terminal_reply`. Old:

```python
    driver = _ScriptedOllama(_chunks(REPLY))
```

New:

```python
    driver = _CountsBlockingCalls("scripted-respond", [_chunks(REPLY)])
```

Old:

```python
    assert len(driver.seen) == 1
```

New:

```python
    assert len(driver.calls) == 1
```

With its imports, new, each line it has already left out:

```python
from collections.abc import Sequence

from support.scripted_ollama import Script, ScriptedOllama
```

10. **`tests/topologies/session/session_tools/stub_runs.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A stand-in for an application's runs: it answers what a test gives it and keeps each call."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from topologies.session.session_tools.run_topology import RunReportView, StartedRunView


class Started:
    def __init__(self, run_id: str, record_root: Path, status: str) -> None:
        self.run_id = run_id
        self.record_root = record_root
        self.status = status


class StubRuns:
    def __init__(
        self, started: StartedRunView | None = None, report: RunReportView | None = None
    ) -> None:
        self.calls: list[tuple[str, tuple[object, ...]]] = []
        self._started = started
        self._report = report

    def is_composite(self, name: str) -> bool:
        return False

    def start(
        self,
        name: str,
        inputs: dict[str, Any],
        *,
        await_completion: bool,
        timeout_seconds: float | None = None,
    ) -> StartedRunView:
        self.calls.append(("start", (name, inputs, await_completion, timeout_seconds)))
        assert self._started is not None, "the test gave no started run"
        return self._started

    def start_composite(self, name: str, inputs: dict[str, Any]) -> object:
        raise AssertionError("no composite here")

    def status(self, run_id: str) -> RunReportView:
        self.calls.append(("status", (run_id,)))
        assert self._report is not None, "the test gave no report"
        return self._report
```

11. **`test_run_topology.py`**. `_Started` and `_StubRuns` go. With its imports, new:

```python
from stub_runs import Started, StubRuns
```

`_StubRuns()` becomes `StubRuns()` where a test expects a refusal. The four tests that set an answer give it as they make the stand-in. Old, in each, with its own values:

```python
    runs = _StubRuns()
    runs.started = _Started("s_topo_abc", record, "finalised")
```

New:

```python
    runs = StubRuns(started=Started("s_topo_abc", record, "finalised"))
```

The same for `"s_topo_async"` and `"s_topo_x"`. For the report. Old:

```python
    runs = _StubRuns()
    runs.report = RunReport("s_topo_p", "finalised", tmp_path, 12.5, {"answer": "42"})
```

New:

```python
    runs = StubRuns(report=RunReport("s_topo_p", "finalised", tmp_path, 12.5, {"answer": "42"}))
```

12. **`test_sandboxed_tool_spawn_real_model.py`**. `_StubRuns` goes. With its imports, new:

```python
from stub_runs import Started, StubRuns
```

In `test_run_topology_dispatches_via_stub_runs`. Old:

```python
    stub = _StubRuns(record_dir=tmp_path / "records")
```

New:

```python
    record_root = tmp_path / "records" / "code_review-run_1234.record"
    stub = StubRuns(started=Started("run_1234", record_root, "running"))
```

Old:

```python
    assert stub.run_topology_calls, "the stub runs owner was not called"
    call = stub.run_topology_calls[-1]
    assert call["application_name"] == "code_review", call
    assert call["inputs"].get("pr") == 1, call
```

New:

```python
    assert stub.calls, "the stub runs owner was not called"
    _kind, (name, inputs, *_settings) = stub.calls[-1]
    assert name == "code_review", stub.calls
    assert isinstance(inputs, dict) and inputs.get("pr") == 1, stub.calls
```

In `test_run_topology_poll_reads_status_via_stub`. Old:

```python
    stub = _StubRuns(record_dir=tmp_path / "records")
```

New:

```python
    record_root = tmp_path / "records" / "run_1234.record"
    stub = StubRuns(report=RunReport("run_abcd", "finalised", record_root, 0.0, {"answer": "42"}))
```

Old:

```python
    assert stub.topology_status_calls, "stub daemon poll was not called"
    call = stub.topology_status_calls[-1]
    assert call["run_id"] == "run_abcd", call
```

New:

```python
    assert stub.calls, "the stub runs owner was not asked"
    assert stub.calls[-1] == ("status", ("run_abcd",)), stub.calls
```

13. The imports nothing reads any more, and the format:

```
git add -A tests
git diff HEAD --name-only -z --diff-filter=AMR -- tests | xargs -0 uv run --project . ruff check --select F401 --fix --quiet
git diff HEAD --name-only -z --diff-filter=AMR -- tests | xargs -0 uv run --project . ruff format
git add -A tests
```

### Content assertions

- Each stand-in is written once:

```
sh -c '! git grep -nE "^class (_ScriptedOllama|_StubRuns|_Started|_Echo)[(:]" -- tests/topologies/session'
test "$(git grep -lE '^class Capture[(:]' -- 'tests/*.py')" = "tests/support/session_turns.py"
```

- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests/topologies/session tests/command_line/test_handoff_verb.py --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-1012.txt" -'
```

- `uv run --project . ruff check --isolated --select F811,F821,F401 tests` returns 0

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/topologies/session/prompt_assembly tests/topologies/session/test_native_streaming_frames.py tests/topologies/session/model_drivers/test_respond_streaming_frames.py tests/topologies/session/session_tools/test_run_topology.py tests/command_line/test_handoff_verb.py -k "not real_model" -q -p no:cacheprovider` returns 0
- `uv run --project . python -m pytest tests/topologies/session/session_tools/test_sandboxed_tool_spawn_real_model.py --collect-only -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior of the app. The tests with a live model are collected here and run at the close of the pass.

## rules

- 7: `tests/support/` is for helpers several folders share. A helper of one folder stands beside its tests, as `session_records.py` does beside those of the command line.
- 12: the copies change for the same reason, when the driver's or the starter's interface changes.
- 15: a stand-in is complete once it is made; its answer is given and not set afterwards, and its count is set in an `__init__` that stands in the class.

## done criteria

A change to how a driver or a starter is called is made in one stand-in.

## notes

**One difference.** In `test_guidance_mid_session.py` and `test_length_tone_controls.py` the copy of `Capture` had a `respond` that was no coroutine, so every turn of those tests ended with the reason `model_error`. With the shared driver the turns are answered. A probe ran the turns of both files with both drivers: the events before each reply are the same and in the same order, and only the `ModelReply` is new. No test of the two files reads a reply or a reason.

The copies in `test_prompt_built_once.py` and `test_reminder_line_and_session_changed.py` answered "done" when their replies ran out, and the shared one "ok". Every test there gives a reply for each call.

The copy in `test_dellm.py` answered "rewritten", and no assertion reads the answer. The copy in `test_handoff_verb.py` answered "ok" and kept no prompts. A probe ran the tests of both files that start a turn with the shared driver, and they passed.

The copy of `_ScriptedOllama` in `test_respond_streaming_frames.py` could be told that it sees images. No test told it so, and the shared one answers no.

The sessions of `long_session.py` have one id where the two files had two; no assertion reads it.

`_Client`, in `test_substrate_tool_arguments.py`, is a third stand-in for the runs. It stays: it writes its calls in the form of the committed table that the test reads, and builds its answers from the table's rows.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Copies of a stand-in that go to one home: one concept.
