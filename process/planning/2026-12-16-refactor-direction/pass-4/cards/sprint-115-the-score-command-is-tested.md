---
id: 115
status: pending
phase: 4
pass_kind: observation
---

# Sprint 115 — the score command is tested

## scope

`tests/examples/conversation/test_score.py` is created and takes the place of `test_score_command.py`, which is removed. It checks what the command prints for a graded record, its three refusals, and that it runs as a module.

## prerequisites

- 110 (creates `score.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/examples/conversation/test_score_command.py`
- `tests/conftest.py`, `repository_root`
- `examples/conversation/score.py`, as card 110 creates it
- `examples/conversation/topology.py`, as card 109 creates it

## signal contract

### Emits

- none; the events are those of the conversation the test runs

### Consumes

- the files under `context_files`

### Invariants

- Every behavior the old file checked is checked here, but for the number of the exit code, which is now argparse's.

## artifact contract

### Files created

- `tests/examples/conversation/test_score.py`

### Files modified

- `tests/examples/conversation/test_score_command.py`, removed

### Edits

**`tests/examples/conversation/test_score.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what the score command prints for a graded record, and what it refuses."""

import asyncio
import re
import subprocess
import sys

import pytest
from msgspec import Struct

from examples.conversation import Conversation, Speaker
from examples.conversation.instruments import Grader
from examples.conversation.score import main
from examples.prompts import prompt_environment
from substrate import Initial, Producer, Topology
from substrate.models.deterministic_responder import DeterministicResponder


def _record_conversation(root, *instruments):
    conversation = Conversation(
        [Speaker(DeterministicResponder(seed=seed), system="") for seed in (0, 1)],
        prompts=prompt_environment("examples.conversation"),
        rounds=3,
        instruments=instruments,
    )
    asyncio.run(conversation.run(root))
    return str(root)


def test_each_speaker_has_a_mean_loss(tmp_path, capsys):
    record = _record_conversation(tmp_path, Grader())

    assert main([record]) == 0

    printed = capsys.readouterr().out
    assert printed.startswith("calibration loss (brier, lower is better):\n")
    lines = re.findall(r"  (S\d): mean=([\d.]+)  n=(\d)", printed)
    assert [(speaker, count) for speaker, _, count in lines] == [("S1", "3"), ("S2", "3")]
    assert all(float(mean) > 0.0 for _, mean, _ in lines)


def test_the_rule_is_the_one_the_flag_names(tmp_path, capsys):
    main([_record_conversation(tmp_path, Grader()), "--rule", "spherical"])

    assert "(spherical, lower is better)" in capsys.readouterr().out


def test_a_record_without_grades_is_refused(tmp_path, capsys):
    record = _record_conversation(tmp_path)

    with pytest.raises(SystemExit) as refused:
        main([record])

    assert refused.value.code == 2
    assert "no Grade events" in capsys.readouterr().err


def test_an_unknown_rule_is_refused(tmp_path, capsys):
    record = _record_conversation(tmp_path, Grader())

    with pytest.raises(SystemExit) as refused:
        main([record, "--rule", "nonesuch"])

    assert refused.value.code == 2
    assert "unknown scoring rule 'nonesuch'" in capsys.readouterr().err


def test_a_malformed_grade_is_refused(tmp_path, capsys):
    class Grade(Struct, frozen=True):
        claim: str

    async def grade_badly(_):
        yield Grade(claim="S1-r1")

    grader = Producer(grade_badly, (Grade,))
    asyncio.run(Topology(producers=(grader,), initial=(Initial(grader, None),)).run(tmp_path))

    with pytest.raises(SystemExit) as refused:
        main([str(tmp_path)])

    assert refused.value.code == 2
    assert "malformed" in capsys.readouterr().err


@pytest.mark.timeout(60)
def test_the_command_runs_as_a_module(tmp_path, repository_root):
    record = _record_conversation(tmp_path, Grader())

    finished = subprocess.run(
        [sys.executable, "-m", "examples.conversation.score", record],
        cwd=repository_root,
        capture_output=True,
        text=True,
        timeout=50,
    )

    assert finished.returncode == 0, finished.stderr
    assert "calibration loss (brier" in finished.stdout
```

**`tests/examples/conversation/test_score_command.py`**: `git rm` the file.

### Content assertions

- `sh -c 'test "$(grep -c "^def test_" tests/examples/conversation/test_score.py)" -eq 6'`
- `sh -c '! test -e tests/examples/conversation/test_score_command.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/conversation/test_score.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/conversation/test_score.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/conversation/test_score.py` returns 0

## observation contract

### Input fixtures

- A conversation with the grader, one without, and a record whose one `Grade` has another shape.

### Expected output

- Two lines of mean loss, three Grades each; or exit code 2 and the reason on standard error.

## rules

- 21: the tests call the command as its user does, and read what it prints.

## done criteria

The six tests pass, and the old file is gone.

## notes

`CHUNKS.md` orders the removal (C12). The four old tests are the first, third, fourth and sixth here. The old command also turned a malformed Grade into a clean refusal, which no test checked; the fifth does.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
