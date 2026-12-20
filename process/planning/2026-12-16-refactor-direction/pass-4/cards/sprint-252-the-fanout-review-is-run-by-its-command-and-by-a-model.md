---
id: 252
status: pending
phase: 4
pass_kind: observation
---

# Sprint 252 — the fan-out review is run by its command, and by a live model

## scope

Two tests are created. `test_command_line.py` checks what `changed_files` finds in a repository made for the test, and that `main()` reviews it. `test_real_model.py` runs the review with a live Ollama model, which the example has had no test for.

## prerequisites

- 016 (creates `require_models`)
- 101 (creates `recorded`)
- 251 (creates `examples/fanout_review/command_line.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/fanout_review/command_line.py`, as card 251 creates it
- `tests/support/ollama_models.py`, as card 016 creates it
- `tests/examples/test_real_model_demos.py`, lines 86–116
- `../substrate-ui/tests/orchestration/applications/test_fanout_review.py`

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `FanoutReview`

### Consumes

- the files under `context_files`

### Invariants

- The repository of the tests is in `tmp_path`.

## artifact contract

### Files created

- `tests/examples/fanout_review/test_command_line.py`
- `tests/examples/fanout_review/test_real_model.py`

### Files modified

- none

### Edits

**`tests/examples/fanout_review/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests which changes of a repository the fan-out review finds, and that its command runs."""

import subprocess

import pytest

from examples.fanout_review import ReviewSubject
from examples.fanout_review.command_line import MAX_DIFF_CHARS, changed_files, main
from substrate.topologies.code_review.topology import VerdictRendered
from tests.support.recorded_events import recorded


def _git(repository, *arguments):
    command = ["git", "-C", str(repository), *arguments]
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout


@pytest.fixture
def repository(tmp_path):
    folder = tmp_path / "repository"
    folder.mkdir()
    _git(folder, "init", "-q")
    _git(folder, "config", "user.email", "t@t")
    _git(folder, "config", "user.name", "t")
    (folder / "calc.py").write_text("def divide(a, b):\n    return a / b\n")
    _git(folder, "add", "-A")
    _git(folder, "commit", "-qm", "init")
    (folder / "calc.py").write_text("def divide(a, b):\n    return a / b  # no zero guard\n")
    return folder


def test_a_changed_file_is_found_and_left_as_it_was(repository):
    before = _git(repository, "status", "--porcelain")

    assert "no zero guard" in changed_files(repository, "HEAD")
    assert _git(repository, "status", "--porcelain") == before


@pytest.mark.parametrize("name", ["notes.py", "my notes.py", "naïve.py", 'a "quoted" name.py'])
def test_a_new_file_is_found_by_any_name(repository, name):
    (repository / name).write_text("def leak(password):\n    print(password)\n")

    assert "print(password)" in changed_files(repository, "HEAD")


@pytest.mark.parametrize("name", ["calc.py", "new.py"], ids=["a changed file", "a new file"])
def test_a_file_that_is_not_utf_8_is_reviewed(repository, name):
    (repository / name).write_bytes(b"def caf\xe9():\n    return 1\n")

    changes = changed_files(repository, "HEAD")

    assert "def caf\N{REPLACEMENT CHARACTER}():" in changes
    assert "return 1" in changes


def test_a_repository_without_changes_says_so(repository):
    _git(repository, "commit", "-qam", "change")

    assert "no changes between HEAD" in changed_files(repository, "HEAD")


def test_a_long_diff_is_cut_and_says_so(repository):
    (repository / "big.py").write_text("# " + "z" * 2 * MAX_DIFF_CHARS + "\n")

    changes = changed_files(repository, "HEAD")

    assert len(changes) < MAX_DIFF_CHARS + 100
    assert "truncated" in changes


def test_a_folder_that_is_no_repository_is_an_error(tmp_path):
    with pytest.raises(subprocess.CalledProcessError):
        changed_files(tmp_path / "nowhere", "HEAD")


def test_the_command_reviews_the_repository_it_is_given(repository, tmp_path):
    flags = ["--repository", str(repository), "--ref", "HEAD", "--root", str(tmp_path / "run")]

    assert main(flags) == 0

    (subject,) = recorded(tmp_path / "run", ReviewSubject)
    assert "no zero guard" in subject.content
    assert len(recorded(tmp_path / "run", VerdictRendered)) == 1


def test_the_quorum_is_the_number_of_critiques_the_judge_reads(repository, tmp_path):
    flags = ["--repository", str(repository), "--ref", "HEAD", "--root", str(tmp_path / "run")]

    main([*flags, "--quorum", "5"])

    (verdict,) = recorded(tmp_path / "run", VerdictRendered)
    assert verdict.n_critiques == 5
```

**`tests/examples/fanout_review/test_real_model.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that the roles see different faults in one change, and a judge decides."""

import subprocess

import pytest

from examples.fanout_review.command_line import main
from substrate.models.model_call import ModelUsage
from substrate.topologies.code_review.topology import CritiquePosted, VerdictRendered
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded

MODEL = "qwen2.5:7b-instruct"
NEW_FILE = """\
def get_user(name):
    q = "SELECT * FROM users WHERE name = '" + name + "'"
    rows = db.execute(q)
    out = []
    for r in rows:
        for s in rows:
            if r.id == s.id: out.append(r)
    return out
"""


@pytest.mark.realmodel
@pytest.mark.timeout(300)
def test_the_roles_differ_and_a_judge_decides(tmp_path):
    require_models(MODEL)
    git = ["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run([*git, "init", "-q"], check=True)
    subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "init"], check=True)
    (tmp_path / "users.py").write_text(NEW_FILE)
    run = tmp_path / "run"

    main(["--model", MODEL, "--repository", str(tmp_path), "--ref", "HEAD", "--root", str(run)])

    critiques = recorded(run, CritiquePosted)
    assert len({critique.summary.lower() for critique in critiques}) >= 2
    assert len(recorded(run, VerdictRendered)) == 1
    assert {usage.model for usage in recorded(run, ModelUsage)} == {MODEL}
```

### Content assertions

- `grep -q "pytest.mark.realmodel" tests/examples/fanout_review/test_real_model.py`
- `sh -c 'test "$(grep -c "^def test_" tests/examples/fanout_review/test_command_line.py)" -eq 8'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/fanout_review` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/fanout_review` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/fanout_review` returns 0

## observation contract

### Input fixtures

- A git repository with one commit and one change; then with a new file under four names, two of which git quotes or splits, with a file in Latin-1, with nothing changed and with a file of 48,000 characters.
- For the live model, a new file with an injection and a loop inside a loop.

### Expected runtime signals

- One `ReviewSubject` that holds the change, and one `VerdictRendered`.
- With `--quorum 5` a verdict on five critiques.
- From the live model at least two different critiques, and no `ModelUsage` of another.

## rules

- 12: `require_models` skips where the model is absent.
- 21: git, the outside world, is a real one on a small repository, and the models are the only stand-ins.

## done criteria

The nine tests, thirteen cases in all, pass; on a machine without the model the live one is skipped with its reason.

## notes

The live test puts the code of `test_code_review_role_divergence_and_cancel` into a repository as a new file and runs the command on it. That test is of `code_review` itself, and the closing group moves it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
