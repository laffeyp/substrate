---
id: 121
status: pending
phase: 4
pass_kind: observation
---

# Sprint 121 — the debate and its flags are tested

## scope

`tests/examples/debate/test_topology.py` checks the order of a debate, the prompts of its two sides and that a topic reaches both. `tests/examples/debate/test_command_line.py` checks a run through `main()` with the example's flags.

## prerequisites

- 101 (creates `tests/support/recorded_events.py`)
- 120 (creates the command line)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/examples/conversation/test_conversation_demos.py`, `test_debate_runs_round_robin`
- `examples/debate/`, as card 120 leaves it

## signal contract

### Emits

- none; the events are those of the debate the test runs

### Consumes

- the files under `context_files`

### Invariants

- What the old test checked of the debate is checked here.

## artifact contract

### Files created

- `tests/examples/debate/test_topology.py`
- `tests/examples/debate/test_command_line.py`

### Files modified

- none

### Edits

**`tests/examples/debate/test_topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the two sides of a debate alternate, each with its own brief on the topic."""

import pytest

from examples.conversation import Turn
from examples.debate import Debate
from examples.debate.ci_configuration import PROMPTS, STAND_INS
from substrate import RunStatus
from tests.support.recorded_events import recorded


async def test_the_sides_alternate_for_three_rounds(tmp_path):
    result = await Debate(*STAND_INS, prompts=PROMPTS).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    turns = [(turn.speaker, turn.round) for turn in recorded(tmp_path, Turn)]
    assert turns == [(1, 1), (2, 1), (1, 2), (2, 2), (1, 3), (2, 3)]


@pytest.mark.parametrize(
    ("side", "opening"),
    [
        ("pro", 'You argue PRO: "Tea is best."\n'),
        ("con", 'You argue CON: "Tea is best." is false.\n'),
    ],
)
def test_each_side_is_briefed_on_the_topic_and_the_rules(side, opening):
    brief = PROMPTS.get_template(f"{side}.j2").render(topic="Tea is best.")

    assert brief.startswith(opening)
    assert brief.endswith("Keep each turn under ~90 words.")
    assert "\nVOICE: first person" in brief


async def test_another_topic_makes_another_debate(tmp_path):
    await Debate(*STAND_INS, prompts=PROMPTS, rounds=1).run(tmp_path / "default")
    await Debate(*STAND_INS, prompts=PROMPTS, topic="Tea is best.", rounds=1).run(tmp_path / "tea")

    assert recorded(tmp_path / "default", Turn) != recorded(tmp_path / "tea", Turn)
```

**`tests/examples/debate/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the flags of the debate reach its run."""

import pytest

from examples.conversation import Turn
from examples.debate.command_line import main
from tests.support.recorded_events import recorded


def test_the_debate_runs_for_the_rounds_it_is_given(tmp_path, capsys):
    root = tmp_path / "debate"

    assert main(["--root", str(root), "--rounds", "2"]) == 0

    assert capsys.readouterr().out == f"{root}\n"
    assert len(recorded(root, Turn)) == 4


def test_the_topic_flag_reaches_the_debate(tmp_path):
    main(["--root", str(tmp_path / "default"), "--rounds", "1"])
    main(["--root", str(tmp_path / "tea"), "--rounds", "1", "--topic", "Tea is best."])

    assert recorded(tmp_path / "default", Turn) != recorded(tmp_path / "tea", Turn)


def test_a_debate_of_no_rounds_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit) as refused:
        main(["--root", str(tmp_path / "debate"), "--rounds", "0"])

    assert refused.value.code == 2
    assert "at least 1 round" in capsys.readouterr().err
    assert not (tmp_path / "debate").exists()
```

### Content assertions

- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/debate/test_topology.py)" -eq 3'`
- `sh -c 'test "$(grep -c "^def test_" tests/examples/debate/test_command_line.py)" -eq 3'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/debate` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/debate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/debate` returns 0

## observation contract

### Input fixtures

- The two stand-ins of the CI configuration.

### Expected runtime signals

- Six `Turn` over three rounds, four over two; the place of the record alone on standard output.
- `--rounds 0` ends with exit code 2 and the reason on standard error, and leaves no record.

## rules

- 21: the debate is run and its record read, as its user would.

## done criteria

The six tests, seven cases, pass.

## notes

The old file `test_conversation_demos.py` holds the tests of three examples. Card 137 removes it, when all three have their new ones.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
