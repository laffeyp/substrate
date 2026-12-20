---
id: 283
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 283 — the host backend names its two questions

## scope

`host.py` asks a model which file to edit and then for the edits. The first question, `pick_file`, is public, because a test asks it. The module takes the type of a model from where it is declared, and imports nothing inside a function.

## prerequisites

- 014 (changes the imports of these files)
- 264, 265, 266 (change what the module calls)

## context_files

- `../standards/python-form.md`, rules 9, 12 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/host.py`
- `research/swebench/workspace.py`, `research/swebench/solver/applier.py`
- `research/tests/swebench/test_assay_swebench_host.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `solve_on_host` takes `instance` and `responder`, refuses an instance that is not screened with the same `ValueError`, gives an empty patch when the model names no file of the repository, and removes its clone.
- Both prompts are the same, letter for letter.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/host.py`
- `research/tests/swebench/test_assay_swebench_host.py`

### Edits

1. **`research/swebench/host.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Solves a SWE-bench instance in a host clone, where a model picks one file and edits it."""

from __future__ import annotations

import asyncio
import shutil
import subprocess
from pathlib import Path
from typing import Any

from research.swebench.solver.applier import apply_candidate
from research.swebench.solver.firewall import firewall_check
from research.swebench.workspace import graded_test_files, host_clone, workspace_diff
from substrate_language_models.model_call import ModelRequest, Responder


def solve_on_host(instance: dict[str, Any], responder: Responder) -> str:
    is_screened, reason = firewall_check(instance)
    if not is_screened:
        raise ValueError(
            f"instance {instance.get('instance_id')} is not firewall-screened: {reason}"
        )
    clone = host_clone(f"https://github.com/{instance['repo']}", instance["base_commit"])
    try:
        issue = str(instance["problem_statement"])
        path = pick_file(responder, issue, _tracked_files(clone))
        if path is None:
            return ""
        content = (Path(clone) / path).read_text(encoding="utf-8", errors="replace")
        apply_candidate(_edits(responder, issue, path, content), clone)
        graded = graded_test_files(str(instance.get("test_patch", "")))
        return workspace_diff(clone, drop_files=frozenset(graded))
    finally:
        shutil.rmtree(clone, ignore_errors=True)


def _tracked_files(clone: str) -> list[str]:
    command = ["git", "-C", clone, "ls-files"]
    return subprocess.run(command, capture_output=True, text=True).stdout.split()


def pick_file(responder: Responder, issue: str, known: list[str]) -> str | None:
    listing = "\n".join(known)
    answer = _answer(
        responder,
        "Which ONE file in this repository most likely needs to be edited to fix the issue?\n\n"
        f"## issue\n{issue}\n\n## repository files\n{listing}\n\n"
        "Reply with exactly one file path from the list above, nothing else.",
    )
    named = answer.strip().partition("\n")[0].strip().strip("`").strip()
    return named if named in known else None


def _edits(responder: Responder, issue: str, path: str, content: str) -> str:
    return _answer(
        responder,
        "Fix the issue by editing the file below. Output ONE OR MORE edit blocks in EXACTLY this format:\n"
        f"# path: {path}\n<<<<<<< SEARCH\n<exact lines to find>\n=======\n<replacement lines>\n>>>>>>> REPLACE\n\n"
        f"## issue\n{issue}\n\n## file: {path}\n```\n{content}\n```\n\nOutput only the edit blocks.",
    )


def _answer(responder: Responder, prompt: str) -> str:
    return asyncio.run(responder.respond(ModelRequest(prompt=prompt))).text


__all__ = ["pick_file", "solve_on_host"]
```

2. **`research/tests/swebench/test_assay_swebench_host.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the host backend picks only a file the repository holds, and edits that one."""

import pytest

from research.swebench import host
from research.swebench.host import pick_file, solve_on_host
from tests.support.model_call_stubs import Says

_KNOWN = ["src/flask/blueprints.py", "src/flask/app.py"]


class _Solves:
    async def respond(self, request):
        edit = (
            "# path: m.py\n<<<<<<< SEARCH\n    return x\n=======\n    return x + 1\n>>>>>>> REPLACE"
        )
        return await Says("m.py" if "Which ONE file" in request.prompt else edit).respond(request)


@pytest.mark.parametrize(
    ("answer", "picked"),
    [
        ("src/flask/blueprints.py", "src/flask/blueprints.py"),
        ("`src/flask/app.py`\nbecause...", "src/flask/app.py"),
        ("src/flask/made_up.py", None),
        ("", None),
    ],
)
def test_pick_file_keeps_only_a_real_repo_path(answer, picked):
    assert pick_file(Says(answer), "issue", _KNOWN) == picked


def test_the_edit_of_the_picked_file_is_the_patch(monkeypatch, git_repository):
    clone = git_repository({"m.py": b"def f(x):\n    return x\n"})
    monkeypatch.setattr(host, "host_clone", lambda _source, _commit: str(clone))

    patch = solve_on_host(
        {"instance_id": "a__a-1", "repo": "a/a", "base_commit": "c", "problem_statement": "i"},
        _Solves(),
    )

    assert "+    return x + 1" in patch
    assert not clone.exists()


def test_a_leaking_instance_is_refused_before_it_is_cloned():
    leaking = {"instance_id": "a__a-1", "FAIL_TO_PASS": ["tests/test_x.py::test_y"]}

    with pytest.raises(ValueError, match="a__a-1 is not firewall-screened"):
        solve_on_host(leaking, Says(""))
```

### Content assertions

- `sh -c '! git grep -nw "_pick_file" -- research'`
- `sh -c '! grep -nE "^ +(from|import) |Protocol" research/swebench/host.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/host.py research/tests/swebench/test_assay_swebench_host.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/host.py research/tests/swebench/test_assay_swebench_host.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/host.py research/tests/swebench/test_assay_swebench_host.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

## observation contract

The tests solve an instance on a local repository with a stand-in model and read the patch.

## rules

- 9: `subprocess` is imported at the top.
- 12: `Responder` is the type of a model, where the module declared it again. One function asks it.
- 21: the question is tested by its public name, and the whole solve by its patch.

## done criteria

The backend is tested from an instance to its patch.

## notes

`host_clone` is replaced in one test because it clones from GitHub; the repository it gives is a real one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, one concept.
