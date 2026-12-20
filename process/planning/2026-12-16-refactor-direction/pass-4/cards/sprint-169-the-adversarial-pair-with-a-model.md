---
id: 169
status: pending
phase: 4
pass_kind: observation
---

# Sprint 169 — the command of the adversarial pair is tested, and the pair with a real model

## scope

Two test files are created in `tests/examples/adversarial_pair/`: one runs the command with its flags, the other runs it with `--model` on a live model and reads from the record that this model answered, and the claim.

## prerequisites

- 016 (creates `require_models`)
- 101 (creates `recorded`)
- 167 (creates the command)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/adversarial_pair/command_line.py`, as card 167 creates it
- `tests/support/ollama_models.py`, as card 016 creates it
- `tests/support/recorded_events.py`, as card 101 creates it
- `tests/examples/test_real_model_demos.py`, lines 224–245

## signal contract

### Emits

- none of its own; the events are the example's

### Consumes

- the files under `context_files`

### Invariants

- `tests/examples/test_real_model_demos.py` does not change; the closing group removes it.

## artifact contract

### Files created

- `tests/examples/adversarial_pair/test_command_line.py`
- `tests/examples/adversarial_pair/test_real_model.py`

### Files modified

- none

### Edits

**`tests/examples/adversarial_pair/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the adversarial pair runs it for the attempts it is given."""

import pytest

from examples.adversarial_pair import Artifact
from examples.adversarial_pair.command_line import main
from tests.support.recorded_events import recorded


@pytest.mark.parametrize(("attempts", "versions"), [("0", [0]), ("1", [0, 1])])
def test_the_command_runs_the_attempts_it_is_given(tmp_path, attempts, versions):
    exit_code = main(["--root", str(tmp_path), "--max-attempts", attempts])

    assert exit_code == 0
    assert [artifact.version for artifact in recorded(tmp_path, Artifact)] == versions


def test_fewer_than_no_attempts_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main(["--root", str(tmp_path), "--max-attempts", "-1"])

    assert "max_attempts must be >= 0, got -1" in capsys.readouterr().err
```

**`tests/examples/adversarial_pair/test_real_model.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a live model finds real flaws and that its pair still stops at its last attempt."""

import pytest

from examples.adversarial_pair import Artifact, Challenge
from examples.adversarial_pair.command_line import main
from substrate.event.lifecycle import InjectionApplied
from substrate.models.model_call import ModelUsage
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded

pytestmark = pytest.mark.realmodel

_MODEL = "qwen2.5:7b-instruct"


@pytest.mark.timeout(180)
def test_the_model_names_a_flaw_in_each_version_until_the_attempts_are_spent(tmp_path):
    require_models(_MODEL)

    exit_code = main(["--root", str(tmp_path), "--model", _MODEL, "--max-attempts", "2"])

    assert exit_code == 0
    assert {usage.model for usage in recorded(tmp_path, ModelUsage)} == {_MODEL}
    challenges = recorded(tmp_path, Challenge)
    assert [artifact.version for artifact in recorded(tmp_path, Artifact)] == [0, 1, 2]
    assert [challenge.version for challenge in challenges] == [0, 1, 2]
    assert all(len(challenge.issue) > 15 for challenge in challenges)
    assert len(recorded(tmp_path, InjectionApplied)) == 3
```

### Content assertions

- `grep -q "pytest.mark.realmodel" tests/examples/adversarial_pair/test_real_model.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/adversarial_pair` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/adversarial_pair` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/adversarial_pair/test_command_line.py tests/examples/adversarial_pair/test_real_model.py` returns 0

## observation contract

### Input fixtures

- The flags `--root` and `--max-attempts`, with 0, 1 and -1, and the model `qwen2.5:7b-instruct` in Ollama.

### Expected runtime signals

- The command writes version 0, or versions 0 and 1; fewer than no attempts are a usage error. The model's run writes versions 0, 1 and 2, a flaw of more than 15 characters for each, and no `ModelUsage` but the named model's.

## rules

- 21: the test replaces nothing of the project; both files call `main` as `__main__.py` does.

## done criteria

All tests pass where the model is present, and the live one is skipped, with its reason, where it is not.

## notes

The live test is `test_adversarial_pair_real_findings_and_bounded_loop`. It goes through the command, with the command's settings and not the old test's, so that a `--model` that does nothing fails it. The old check that a finding holds no `issue@v` looked for a stand-in that no longer exists.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
