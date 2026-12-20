---
id: 128
status: pending
phase: 4
pass_kind: observation
---

# Sprint 128 — the prisoner's dilemma and its flag are tested

## scope

`tests/examples/prisoners_dilemma/test_topology.py` checks the one round, who decides, and how an answer is read. `tests/examples/prisoners_dilemma/test_command_line.py` checks a run through `main()`.

## prerequisites

- 101 (creates `tests/support/recorded_events.py`)
- 127 (creates the command line)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/examples/conversation/test_conversation_demos.py`, the two tests of the dilemma
- `examples/prisoners_dilemma/`, as card 127 leaves it

## signal contract

### Emits

- none; the events are those of the dilemma the test runs

### Consumes

- the files under `context_files`

### Invariants

- What the old tests checked of the dilemma is checked here.

## artifact contract

### Files created

- `tests/examples/prisoners_dilemma/test_topology.py`
- `tests/examples/prisoners_dilemma/test_command_line.py`

### Files modified

- none

### Edits

**`tests/examples/prisoners_dilemma/test_topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that each prisoner speaks once, and that what it says is read as its decision."""

import pytest

from examples.conversation import Turn
from examples.prisoners_dilemma import Choice, Decision, PrisonersDilemma
from examples.prisoners_dilemma.ci_configuration import PROMPTS, STAND_INS
from substrate import RunStatus, read_record
from substrate.models.deterministic_responder import DeterministicResponder
from tests.support.recorded_events import recorded


async def test_each_prisoner_speaks_once(tmp_path):
    result = await PrisonersDilemma(*STAND_INS, prompts=PROMPTS).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    assert [(turn.speaker, turn.round) for turn in recorded(tmp_path, Turn)] == [(1, 1), (2, 1)]


async def test_each_decision_is_recorded_by_the_prisoner_who_made_it(tmp_path):
    await PrisonersDilemma(*STAND_INS, prompts=PROMPTS).run(tmp_path)

    decisions = [frame for frame in read_record(tmp_path) if frame["kind"] == "Decision"]
    assert [(frame["payload"]["prisoner"], frame["producer"]["kind"]) for frame in decisions] == [
        (1, "speaker-1"),
        (2, "speaker-2"),
    ]


@pytest.mark.parametrize(
    ("answer", "choices"),
    [
        ("He will fold.\nTALK", [Choice.TALK, Choice.TALK]),
        ("I owe him that much.\nStay  silent", [Choice.SILENT, Choice.SILENT]),
        ("Silent men lose. I talk.", [Choice.TALK, Choice.TALK]),
        ("I need more time.", []),
    ],
)
async def test_a_decision_is_read_from_what_a_prisoner_says(tmp_path, answer, choices):
    prisoner = DeterministicResponder(menu=[answer])

    await PrisonersDilemma(prisoner, prisoner, prompts=PROMPTS).run(tmp_path)

    assert [decision.choice for decision in recorded(tmp_path, Decision)] == choices
```

**`tests/examples/prisoners_dilemma/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the flags of the prisoner's dilemma reach its run."""

import pytest

from examples.prisoners_dilemma import Decision
from examples.prisoners_dilemma.command_line import main
from tests.support.recorded_events import recorded


def test_the_dilemma_runs_into_the_folder_it_is_given(tmp_path, capsys):
    root = tmp_path / "dilemma"

    assert main(["--root", str(root)]) == 0

    assert capsys.readouterr().out == f"{root}\n"
    assert [decision.prisoner for decision in recorded(root, Decision)] == [1, 2]


def test_the_prisoners_may_be_given_more_rounds(tmp_path):
    main(["--root", str(tmp_path), "--rounds", "2"])

    assert [decision.prisoner for decision in recorded(tmp_path, Decision)] == [1, 2, 1, 2]


def test_a_dilemma_of_no_rounds_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit) as refused:
        main(["--root", str(tmp_path / "dilemma"), "--rounds", "0"])

    assert refused.value.code == 2
    assert "at least 1 round" in capsys.readouterr().err
    assert not (tmp_path / "dilemma").exists()
```

### Content assertions

- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/prisoners_dilemma/test_topology.py)" -eq 3'`
- `sh -c 'test "$(grep -c "^def test_" tests/examples/prisoners_dilemma/test_command_line.py)" -eq 3'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/prisoners_dilemma` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/prisoners_dilemma` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/prisoners_dilemma` returns 0

## observation contract

### Input fixtures

- The stand-ins of the CI configuration, and a stand-in whose menu holds one answer.

### Expected runtime signals

- Two `Turn` and two `Decision`, each `Decision` from the speaker it names; no `Decision` from an answer that holds neither word.
- `--rounds 0` ends with exit code 2 and the reason on standard error, and leaves no record.

## rules

- 21: the reading of an answer is tested through a run, not through the regular expressions.

## done criteria

The six tests, nine cases, pass.

## notes

`test_prisoners_dilemma_one_shot` and `test_prisoners_dilemma_decision_is_on_the_record` of the old file are the first two tests here. Card 137 removes that file.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
