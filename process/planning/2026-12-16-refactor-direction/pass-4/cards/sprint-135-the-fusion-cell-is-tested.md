---
id: 135
status: pending
phase: 4
pass_kind: observation
---

# Sprint 135 — the two analysts and their flag are tested

## scope

`tests/examples/intel_asymmetry/test_topology.py` checks the turns, who makes each call, how an answer is read, and that the same stand-ins give the same record. `tests/examples/intel_asymmetry/test_command_line.py` checks a run through `main()`.

## prerequisites

- 101 (creates `tests/support/recorded_events.py`)
- 134 (creates the command line)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/examples/conversation/test_conversation_demos.py`, the two tests of the analysts
- `examples/intel_asymmetry/`, as card 134 leaves it

## signal contract

### Emits

- none; the events are those of the run the test makes

### Consumes

- the files under `context_files`

### Invariants

- What the old tests checked of the analysts is checked here.

## artifact contract

### Files created

- `tests/examples/intel_asymmetry/test_topology.py`
- `tests/examples/intel_asymmetry/test_command_line.py`

### Files modified

- none

### Edits

**`tests/examples/intel_asymmetry/test_topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that both analysts end each turn with a call, and how a call is read from an answer."""

import pytest

from examples.conversation import Turn
from examples.intel_asymmetry import Assessment, IntelAsymmetry, JointCall
from examples.intel_asymmetry.ci_configuration import PROMPTS, STAND_INS
from substrate import first_divergence, read_record
from substrate.models.deterministic_responder import DeterministicResponder
from tests.support.recorded_events import recorded


async def test_each_turn_ends_with_the_call_of_its_analyst(tmp_path):
    await IntelAsymmetry(*STAND_INS, prompts=PROMPTS).run(tmp_path)

    calls = recorded(tmp_path, JointCall)
    assert [call.analyst for call in calls] == [1, 2, 1, 2, 1, 2]
    assert [turn.speaker for turn in recorded(tmp_path, Turn)] == [1, 2, 1, 2, 1, 2]
    makers = [f["producer"]["kind"] for f in read_record(tmp_path) if f["kind"] == "JointCall"]
    assert makers == [f"speaker-{call.analyst}" for call in calls]


@pytest.mark.parametrize(
    ("answer", "assessment", "confidence"),
    [
        ("ASSESSMENT: Routine CONFIDENCE: 75%", Assessment.ROUTINE, 75),
        ("An attack? No. ASSESSMENT: routine", Assessment.ROUTINE, 50),
        ("30% at first, now 80% that they pre-position.", Assessment.OFFENSIVE, 80),
        ("A spring exercise, 65%.", Assessment.ROUTINE, 65),
        ("Call it 40%.", Assessment.UNCERTAIN, 40),
        ("ASSESSMENT: offensive CONFIDENCE: 250%", Assessment.OFFENSIVE, 100),
    ],
)
async def test_a_call_is_read_from_an_answer(tmp_path, answer, assessment, confidence):
    analyst = DeterministicResponder(menu=[answer])

    await IntelAsymmetry(analyst, analyst, prompts=PROMPTS, rounds=1).run(tmp_path)

    assert recorded(tmp_path, JointCall) == [
        JointCall(analyst=1, assessment=assessment, confidence=confidence),
        JointCall(analyst=2, assessment=assessment, confidence=confidence),
    ]


async def test_an_answer_without_a_call_records_none(tmp_path):
    analyst = DeterministicResponder(menu=["What do you see of their materiel?"])

    await IntelAsymmetry(analyst, analyst, prompts=PROMPTS, rounds=1).run(tmp_path)

    assert recorded(tmp_path, JointCall) == []


async def test_the_same_stand_ins_give_the_same_record(tmp_path):
    for name in ("first", "second"):
        await IntelAsymmetry(*STAND_INS, prompts=PROMPTS).run(tmp_path / name)

    assert first_divergence(tmp_path / "first", tmp_path / "second") is None
```

**`tests/examples/intel_asymmetry/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the flags of the two analysts reach their run."""

import pytest

from examples.intel_asymmetry import JointCall
from examples.intel_asymmetry.command_line import main
from tests.support.recorded_events import recorded


def test_the_analysts_run_for_the_rounds_they_are_given(tmp_path, capsys):
    root = tmp_path / "analysts"

    assert main(["--root", str(root), "--rounds", "2"]) == 0

    assert capsys.readouterr().out == f"{root}\n"
    assert [call.analyst for call in recorded(root, JointCall)] == [1, 2, 1, 2]


def test_analysts_without_a_round_are_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit) as refused:
        main(["--root", str(tmp_path / "analysts"), "--rounds", "0"])

    assert refused.value.code == 2
    assert "at least 1 round" in capsys.readouterr().err
    assert not (tmp_path / "analysts").exists()
```

### Content assertions

- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/intel_asymmetry/test_topology.py)" -eq 4'`
- `sh -c 'test "$(grep -c "^def test_" tests/examples/intel_asymmetry/test_command_line.py)" -eq 2'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/intel_asymmetry` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/intel_asymmetry` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/intel_asymmetry` returns 0

## observation contract

### Input fixtures

- The stand-ins of the CI configuration, and a stand-in whose menu holds one answer.

### Expected runtime signals

- Six `Turn` and six `JointCall` over three rounds, each call from the speaker it names.
- `--rounds 0` ends with exit code 2 and the reason on standard error, and leaves no record.

## rules

- 21: the reading of an answer is tested through a run, not through the regular expressions.

## done criteria

The six tests, eleven cases, pass.

## notes

`test_intel_asymmetry_runs_and_is_deterministic` of the old file is the first and the fourth test here; `test_intel_asymmetry_jointcall_is_on_the_record` is the first and the second, and `recorded` refuses an assessment that is not one of the three. Card 137 removes that file.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
