---
id: 170
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 170 — the gate and the coding flow are tested apart

## scope

The tests of the gate stand in `test_gate.py`, those of the flow in `test_coding_flow.py`, and the one that needs live models in `test_real_model.py`. The four remaining old files become these three, beside `test_drafter.py` and `test_command_line.py`.

## prerequisites

- 166, 167, 168 (the code under test, and `test_drafter.py`)
- 169 (the last card that adds a test to the folder)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `example_topologies/coding_flow/`, its modules
- `tests/example_topologies/coding_flow/test_coding_flow.py`, `test_coding_flow_declared.py`, `test_coding_gate_kills_its_group.py`, `test_coding_gate_python_home.py`
- `tests/support/ollama_models.py`, `python_home.py`, `model_call_stubs.py` and `recorded_events.py`
- `tests/conftest.py`, the fixtures `released` and `repository_root`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every behavior the old tests check is still checked; the notes say where.

## artifact contract

### Files created

- `tests/example_topologies/coding_flow/test_gate.py`, by `git mv` from `test_coding_gate_kills_its_group.py`
- `tests/example_topologies/coding_flow/test_real_model.py`, by `git mv` from `test_coding_flow_declared.py`

### Files modified

- `tests/example_topologies/coding_flow/test_coding_flow.py`
- `tests/example_topologies/coding_flow/test_coding_gate_python_home.py`, removed

### Edits

```
git mv tests/example_topologies/coding_flow/test_coding_gate_kills_its_group.py tests/example_topologies/coding_flow/test_gate.py
git mv tests/example_topologies/coding_flow/test_coding_flow_declared.py tests/example_topologies/coding_flow/test_real_model.py
git rm tests/example_topologies/coding_flow/test_coding_gate_python_home.py
```

**`test_gate.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the coding flow's gate: the files it takes, what it refuses, and how it ends a command."""

import os
import subprocess
import time

import pytest

from example_topologies.coding_flow.gate import (
    gate_environment,
    parse_artifacts,
    run_gate,
    sanitize_candidate_artifacts,
)
from example_topologies.coding_flow.task import kvstore_task
from substrate_command_line.interpreter import (
    OWN_PYTHONHOME,
    own_interpreter_env,
    release_python_home,
)
from tests.support.python_home import BUNDLE

ANY_FILE = {"a.txt": "x"}


def _sleepers(command):
    listed = subprocess.run(["ps", "-axo", "command="], capture_output=True, text=True, check=True)
    return [
        line for line in listed.stdout.splitlines() if command in line and "ps -axo" not in line
    ]


def test_each_named_block_of_a_reply_is_a_file():
    artifacts = parse_artifacts(kvstore_task().ci_good)

    assert set(artifacts) == {"store.py", "router.py"}
    assert "class Store" in artifacts["store.py"]
    assert "def handle" in artifacts["router.py"]


def test_a_file_may_be_named_inside_its_block():
    reply = "```python\n# path: a.py\n\nx = 1\n```\n\n```\nno name\n```"

    assert parse_artifacts(reply) == {"a.py": "x = 1"}


def test_a_candidate_may_not_bring_its_own_tests_or_settings():
    written = ["store.py", "test_store.py", "a/store_test.py", "conftest.py", "a/PyProject.toml"]

    assert list(sanitize_candidate_artifacts(dict.fromkeys(written, ""))) == ["store.py"]


@pytest.mark.parametrize(("draft", "passes"), [("ci_good", True), ("ci_bad", False)])
def test_the_gate_tells_a_right_program_from_a_wrong_one(draft, passes):
    task = kvstore_task()

    result = run_gate({**parse_artifacts(getattr(task, draft)), **task.fixtures}, task.gate)

    assert result.passed is passes
    assert (result.returncode == 0) is passes
    assert "passed in <t>s" in result.summary


@pytest.mark.parametrize(
    ("artifacts", "summary"),
    [
        ({}, "no artifacts: the candidate wrote no files"),
        ({"../escape.py": ""}, "candidate wrote a path outside the sandbox: '../escape.py'"),
    ],
)
def test_files_the_gate_cannot_take_are_refused(artifacts, summary):
    result = run_gate(artifacts, "true")

    assert (result.passed, result.returncode, result.summary) == (False, -1, summary)


def test_a_command_that_is_not_installed_is_said_to_be_missing():
    result = run_gate(ANY_FILE, "no-such-command-of-a-gate")

    assert (result.passed, result.returncode) == (False, 127)
    assert result.summary.startswith("gate tool not installed in this environment: ")


def test_the_gate_runs_in_the_environment_it_is_given():
    given = {"PATH": "/usr/bin:/bin", "GATE_MARK": "given"}

    assert run_gate(ANY_FILE, 'test "$GATE_MARK" = given', environment=given).passed
    assert not run_gate(ANY_FILE, 'test "$GATE_MARK" = given').passed


@pytest.mark.parametrize("gate", ["sleep 8.{tag}; echo done", "sleep 8.{tag} & wait"])
def test_a_gate_that_runs_too_long_leaves_no_process_behind(gate):
    tag = str(time.monotonic_ns() % 10_000_000).zfill(7)

    result = run_gate(ANY_FILE, gate.format(tag=tag), timeout=1.0)

    deadline = time.monotonic() + 3
    while _sleepers(f"sleep 8.{tag}") and time.monotonic() < deadline:
        time.sleep(0.05)
    assert not result.passed
    assert result.summary == "gate timed out after 1s"
    assert _sleepers(f"sleep 8.{tag}") == []


def test_a_group_that_ended_before_it_was_killed_is_still_a_time_out(monkeypatch):
    kill_group = os.killpg

    def kill_then_refuse(group, number):
        kill_group(group, number)
        raise PermissionError(1, "Operation not permitted")

    monkeypatch.setattr(os, "killpg", kill_then_refuse)

    result = run_gate(ANY_FILE, "sleep 8", timeout=0.5)

    assert not result.passed
    assert result.summary == "gate timed out after 0.5s"


def test_the_gate_gets_the_python_home_back(released):
    assert gate_environment(own_interpreter_env())["PYTHONHOME"] == BUNDLE


def test_the_gate_gets_no_python_home_where_there_was_none(monkeypatch):
    monkeypatch.delenv("PYTHONHOME", raising=False)
    monkeypatch.delenv(OWN_PYTHONHOME, raising=False)

    release_python_home()

    assert OWN_PYTHONHOME not in os.environ
    assert "PYTHONHOME" not in gate_environment(own_interpreter_env())
```

**`test_coding_flow.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the coding flow: the draft that passes wins, a failed round is mended, and it gives up."""

from example_topologies.best_of_n import Candidate, Draft, Exhausted, Solved, Verdict
from example_topologies.coding_flow import CodingFlow, CodingTask, kvstore_task
from example_topologies.coding_flow.ci_configuration import ci_responders
from substrate import Topology, read_record
from substrate.event.lifecycle import ProducerFailed
from substrate_testing.exception_repr_sites import sites_writing_a_repr
from tests.support.model_call_stubs import Raises, Remembers, Says
from tests.support.recorded_events import recorded

TASK = kvstore_task()


def _outcome(events):
    return next((event for event in events if event["kind"] in ("Solved", "Exhausted")), None)


class MendsWhatFailed(Remembers):
    async def respond(self, request):
        self._text = TASK.ci_good if "FAILED the gate" in request.prompt else TASK.ci_bad
        return await super().respond(request)


async def test_every_draft_is_tested_and_the_one_that_passes_wins(tmp_path):
    await CodingFlow(TASK, responders=ci_responders(TASK, 3), n=3).run(tmp_path)

    verdicts = recorded(tmp_path, Verdict)
    assert len(verdicts) == 3
    assert sum(verdict.passed for verdict in verdicts) == 1
    passed = {verdict.slot: verdict.passed for verdict in verdicts}
    assert passed == {0: False, 1: False, 2: True}
    assert recorded(tmp_path, Solved) == [Solved(round=1, slot=2)]
    outcome = _outcome(list(read_record(tmp_path)))
    assert outcome is not None and outcome["kind"] == "Solved"
    assert any(
        verdict.slot == outcome["payload"]["slot"] and verdict.passed for verdict in verdicts
    )


async def test_a_failed_round_is_mended_with_what_the_gate_said(tmp_path):
    writers = [MendsWhatFailed(TASK.ci_bad) for _ in range(3)]

    await CodingFlow(TASK, responders=writers, n=3, max_rounds=2).run(tmp_path)

    verdicts = recorded(tmp_path, Verdict)
    failed = [verdict for verdict in verdicts if verdict.round == 1]
    assert {verdict.slot for verdict in failed} == {0, 1, 2}
    assert all(not verdict.passed and verdict.returncode == 1 for verdict in failed)
    expected = "\n\n".join(
        f"[candidate {verdict.slot}] gate exit {verdict.returncode}\n{verdict.summary}"
        for verdict in failed
    )
    told = [draft.context for draft in recorded(tmp_path, Draft) if draft.round == 2]
    assert len(told) == 3
    for writer, failures in zip(writers, told, strict=True):
        assert failures == expected
        assert writer.requests[1].prompt == (
            f"{TASK.spec}\n\nA PRIOR attempt FAILED the gate. Return a corrected full set of files. "
            f"The gate output was:\n{failures}"
        )
    winner = next(verdict for verdict in verdicts if verdict.passed)
    assert winner.round == 2
    assert recorded(tmp_path, Solved) == [Solved(round=2, slot=winner.slot)]
    assert len(verdicts) == 6
    outcome = _outcome(list(read_record(tmp_path)))
    assert outcome is not None and outcome["kind"] == "Solved"
    assert outcome["payload"]["round"] == 2


async def test_the_flow_gives_up_after_its_last_round(tmp_path):
    await CodingFlow(
        TASK,
        responders=[MendsWhatFailed(TASK.ci_bad) for _ in range(3)],
        n=3,
        max_rounds=1,
    ).run(tmp_path)

    assert [verdict.passed for verdict in recorded(tmp_path, Verdict)] == [False, False, False]
    assert recorded(tmp_path, Exhausted) == [Exhausted(rounds=1)]
    outcome = _outcome(list(read_record(tmp_path)))
    assert outcome is not None and outcome["kind"] == "Exhausted"
    assert outcome["payload"]["rounds"] == 1


async def test_a_model_that_fails_ends_the_flow_and_no_producer_fails(tmp_path):
    await CodingFlow(TASK, responders=[Raises()], n=2, max_rounds=1).run(tmp_path)

    candidates = recorded(tmp_path, Candidate)
    assert len(candidates) == 2
    assert all("model call failed" in candidate.response for candidate in candidates)
    assert recorded(tmp_path, Exhausted) == [Exhausted(rounds=1)]
    assert recorded(tmp_path, ProducerFailed) == []


async def test_the_files_of_the_task_stand_against_a_draft_that_writes_them_too(tmp_path):
    task = CodingTask(
        name="collide",
        spec="Write f.",
        gate="grep -q fixed notes.txt",
        fixtures={"notes.txt": "fixed\n"},
        ci_good="",
        ci_bad="",
    )
    draft = "# path: notes.txt\n```\nforged\n```"

    await CodingFlow(task, responders=[Says(draft)], n=1).run(tmp_path)

    assert recorded(tmp_path, Solved) == [Solved(round=1, slot=0)]


def test_the_flow_includes_the_engine_and_starts_its_seeder():
    flow = CodingFlow(responders=[Says("files")])

    assert isinstance(flow, Topology)
    assert [producer.kind for producer in flow.producers] == [
        "seeder",
        "drafter",
        "validator",
        "judge",
    ]
    assert [trigger.id for trigger in flow.triggers] == ["draft", "validate", "judge"]
    assert [view.wire_name for view in flow.views] == ["verdicts"]
    assert [initial.producer.kind for initial in flow.initial] == ["seeder"]


def test_no_error_is_recorded_by_its_repr(repository_root):
    folder = repository_root / "example_topologies"

    assert not sites_writing_a_repr(["coding_flow/topology.py"], folder)
```

**`test_real_model.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on live models that every draft is tested by the gate, and the flow comes to an end."""

import pytest

from example_topologies.best_of_n import Candidate, Exhausted, Solved, Verdict
from example_topologies.coding_flow.command_line import main
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded

MODELS = ["qwen2.5-coder:7b", "qwen2.5:7b-instruct"]


@pytest.mark.realmodel
@pytest.mark.timeout(600)
def test_models_write_until_a_program_passes_or_the_rounds_end(tmp_path):
    require_models(*MODELS)

    main(["--model", *MODELS, "--candidates", "2", "--timeout", "180", "--root", str(tmp_path)])

    drafted = {(draft.round, draft.slot) for draft in recorded(tmp_path, Candidate)}
    tested = {(verdict.round, verdict.slot) for verdict in recorded(tmp_path, Verdict)}
    ends = recorded(tmp_path, Solved) + recorded(tmp_path, Exhausted)
    assert drafted
    assert tested == drafted
    assert len(ends) == 1
```

The format:

```
uv run --locked --extra dev --python 3.12 ruff format tests/example_topologies/coding_flow
```

### Content assertions

- `sh -c 'test "$(ls tests/example_topologies/coding_flow/test_*.py | wc -l)" -eq 5'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/example_topologies/coding_flow` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,RUF006,PT011 tests/example_topologies/coding_flow` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/example_topologies/coding_flow` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/example_topologies/coding_flow tests/test_structure.py` returns 0

## observation contract

The tests run real gates and read real records. With Ollama and the two models on the machine, `test_real_model.py` runs them.

## rules

- 9: every import stands at the top.
- 12: `recorded`, `require_models`, `Says`, `Raises` and `Remembers` are the shared helpers; the file had its own of each.
- 21: each test checks one behavior, named by it.

## done criteria

The folder has one file of tests for the gate, one for the flow, one for the drafter, one for the command and one for live models.

## notes

### Correction after this card is built

The broader check of card 183 found a scheduling assumption in the test this card added. Both the old `_judge_body` and the new `decide_round` use verdicts in record order: the gates run concurrently, so slot 0 need not finish first. The original pre-refactor test required a second-round success and six verdicts, not a particular winning slot. The corrected function above checks the complete failure text in recorded order, all three failed slots, every retry prompt, and the first passing verdict's winning slot; it retains the original round, verdict-count and first-terminal checks.

For a worktree where 170 is already built, change only `test_a_failed_round_is_mended_with_what_the_gate_said` in `tests/example_topologies/coding_flow/test_coding_flow.py`. Its current old body is:

```python
async def test_a_failed_round_is_mended_with_what_the_gate_said(tmp_path):
    writers = [MendsWhatFailed(TASK.ci_bad) for _ in range(3)]

    await CodingFlow(TASK, responders=writers, n=3, max_rounds=2).run(tmp_path)

    told = [draft.context for draft in recorded(tmp_path, Draft) if draft.round == 2]
    assert len(told) == 3
    for writer, failures in zip(writers, told, strict=True):
        assert failures.startswith("[candidate 0] gate exit 1\n")
        assert writer.requests[1].prompt == (
            f"{TASK.spec}\n\nA PRIOR attempt FAILED the gate. Return a corrected full set of files. "
            f"The gate output was:\n{failures}"
        )
    assert recorded(tmp_path, Solved) == [Solved(round=2, slot=0)]
    assert len(recorded(tmp_path, Verdict)) == 6
    outcome = _outcome(list(read_record(tmp_path)))
    assert outcome is not None and outcome["kind"] == "Solved"
    assert outcome["payload"]["round"] == 2
```

Replace it with the corrected function in the whole-file block above. Do not repeat the moves or change any other file. Run these scoped commands, each returning 0, and commit this one file through the normal hook before resuming 183:

```sh
uv run --locked --extra dev --python 3.12 ruff format tests/example_topologies/coding_flow/test_coding_flow.py
uv run --locked --extra dev --python 3.12 ruff check tests/example_topologies/coding_flow/test_coding_flow.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/example_topologies/coding_flow/test_coding_flow.py
uv run --locked --extra dev --python 3.12 pytest tests/example_topologies/coding_flow/test_coding_flow.py tests/test_structure.py
git add tests/example_topologies/coding_flow/test_coding_flow.py
git -c core.hooksPath=.githooks commit -m "pass 5, card 170: check correction in recorded verdict order"
```

Build correction (E5, 2026-12-20): the winner still has exactly three verdicts, and the correction still uses three responders and two rounds with six verdicts. The original first-terminal-event checks remain for winning, correction and exhaustion. Both timeout cases still assert failure, the failed-drafter case checks every candidate's failure text, and the declaration still checks `isinstance(flow, Topology)`. The process-list helper retains its exclusion of its own `ps` command. The exhaustion case retains the original three-candidate setup.

Where the old tests are now. In `test_gate.py`: the two that run the gate on a good and a bad program, the named blocks, no artifacts, the path outside, the given environment, the two of the time limit and the two of the Python home. In `test_coding_flow.py`: the draft that wins, the round that is mended, giving up, the model that fails, the fixtures that win, the declaration and the repr. `test_fixtures_win_over_a_colliding_candidate_file` joined the files by itself; the new test has the flow do it. The walkthrough chose among six models whichever were there; like every other example topology's, it now names its models and skips when one is missing.

Tested for the first time: a name inside a block, what a candidate may not bring, and a command that is not installed.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] The tests of one folder, one concept.
