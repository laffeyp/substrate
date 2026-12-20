---
id: 271
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 271 — the localizer is a body a Producer runs

## scope

`localizer_factory` returns the body of the `localizer` Producer, where it returned a function that returned it, and says what the body yields. The parser of suspect files names what it looks for. The test reads the record by type.

## prerequisites

- 014 (changes the imports of these files)
- 161 (writes `example_topologies/recorded_events.py`)

## context_files

- `../standards/python-form.md`, rules 12, 14, 16 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/solver/localize.py`, `research/swebench/solver/records.py`
- `research/swebench/solver/assemble.py`, its one call of the localizer
- `research/tests/swebench/solver/test_swebench_localize.py`
- `example_topologies/recorded_events.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The body keeps its qualified name, `localizer_factory.<locals>.localize`, and yields the usage, `SuspectFiles` and `EditLocations` in that order, so the committed record does not change.
- `build_localize_prompt`, `parse_suspect_files`, `full_recall_at_k` and `recall_at_k` keep their parameters and what they give.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solver/localize.py`
- `research/tests/swebench/solver/test_swebench_localize.py`
- `research/swebench/solver/assemble.py`, one line

### Edits

1. **`research/swebench/solver/localize.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The localization Producer that asks a model for suspect files, and recall measures over them."""

from __future__ import annotations

import re
from collections.abc import AsyncIterator, Callable

from research.swebench.solver.records import EditLocations, SuspectFiles
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder

type LocalizerBody = Callable[[None], AsyncIterator[ModelUsage | SuspectFiles | EditLocations]]

_SUFFIX = re.compile(r"\.\w+$")


def build_localize_prompt(issue: str, repo_skeleton: str) -> str:
    return "\n".join(
        [
            "Identify the files most likely to need changes to fix the issue.",
            "",
            "## issue",
            issue,
            "",
            "## repository files",
            repo_skeleton,
            "",
            "List the suspect file paths, one per line, most-likely first. Paths only, no prose.",
        ]
    )


def parse_suspect_files(response: str, known: set[str] | None = None) -> list[str]:
    lines = (line.strip().strip("`-*").strip() for line in response.splitlines())
    paths = dict.fromkeys(line for line in lines if _is_path(line))
    return [path for path in paths if known is None or path in known]


def _is_path(text: str) -> bool:
    return " " not in text and ("/" in text or _SUFFIX.search(text) is not None)


def localizer_factory(
    responder: Responder,
    issue: str,
    repo_skeleton: str,
    known_files: set[str],
    *,
    top_k: int = 5,
) -> LocalizerBody:
    async def localize(
        _given: None,
    ) -> AsyncIterator[ModelUsage | SuspectFiles | EditLocations]:
        reply = await responder.respond(
            ModelRequest(prompt=build_localize_prompt(issue, repo_skeleton))
        )
        yield reply.usage
        files = tuple(parse_suspect_files(reply.text, known_files)[:top_k])
        yield SuspectFiles(files=files)
        yield EditLocations(targets=files)

    return localize


def full_recall_at_k(suspect_files: tuple[str, ...] | list[str], gold_files: set[str]) -> bool:
    return gold_files.issubset(suspect_files)


def recall_at_k(suspect_files: tuple[str, ...] | list[str], gold_files: set[str]) -> float:
    if not gold_files:
        return 1.0
    return len(gold_files.intersection(suspect_files)) / len(gold_files)
```

2. **`research/swebench/solver/assemble.py`**. Old:

```python
        localizer_factory(responders[0], issue, repo_skeleton, known_files, top_k=top_k)(),
```

New:

```python
        localizer_factory(responders[0], issue, repo_skeleton, known_files, top_k=top_k),
```

3. **`research/tests/swebench/solver/test_swebench_localize.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the localizer's suspect-file parser, its recall at k, and its records in a run."""

from example_topologies.recorded_events import recorded
from research.swebench.solver.localize import (
    full_recall_at_k,
    localizer_factory,
    parse_suspect_files,
    recall_at_k,
)
from research.swebench.solver.records import EditLocations, SuspectFiles
from substrate import Initial, Producer, Topology
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import ModelUsage


def test_parse_suspect_files_filters_to_known_and_dedupes() -> None:
    response = "src/app.py\nnonexistent.py\n- src/util.py\njust prose here\nsrc/app.py\n"
    known = {"src/app.py", "src/util.py", "src/other.py"}

    assert parse_suspect_files(response, known) == ["src/app.py", "src/util.py"]


def test_parse_suspect_files_keeps_every_path_when_none_are_known() -> None:
    assert parse_suspect_files("`src/app`\nsetup.py\nprose\n\n") == ["src/app", "setup.py"]


def test_full_recall_at_k_is_the_localization_ceiling() -> None:
    assert full_recall_at_k(("a.py", "b.py", "c.py"), {"a.py", "b.py"}) is True
    assert full_recall_at_k(("a.py", "c.py"), {"a.py", "b.py"}) is False


def test_recall_at_k_is_fractional() -> None:
    assert recall_at_k(("a.py", "c.py"), {"a.py", "b.py"}) == 0.5
    assert recall_at_k(("a.py", "b.py"), {"a.py", "b.py"}) == 1.0
    assert recall_at_k((), {"a.py"}) == 0.0


async def test_localizer_emits_suspects_and_edit_locations(tmp_path) -> None:
    files = ("src/app.py", "src/util.py")
    localizer = Producer(
        localizer_factory(
            DeterministicResponder(seed=0, menu=["src/app.py\nsrc/util.py\n"]),
            "f returns the wrong value",
            "src/app.py\nsrc/util.py\ntests/test_app.py",
            known_files={*files, "tests/test_app.py"},
        ),
        (SuspectFiles, EditLocations, ModelUsage),
        deterministic=False,
    )

    await Topology(producers=(localizer,), initial=(Initial(localizer, None),)).run(tmp_path)

    assert recorded(tmp_path, SuspectFiles) == [SuspectFiles(files=files)]
    assert recorded(tmp_path, EditLocations) == [EditLocations(targets=files)]
    assert len(recorded(tmp_path, ModelUsage)) == 1
```

### Content assertions

- `sh -c '! grep -nE "Any|lambda" research/swebench/solver/localize.py'`
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py swebench_repair` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/solver research/tests/swebench/solver/test_swebench_localize.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/solver research/tests/swebench/solver/test_swebench_localize.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/solver/localize.py research/tests/swebench/solver/test_swebench_localize.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/solver` returns 0

## observation contract

The repair topology is run again and compared with its committed record, event for event.

## rules

- 12: `dict.fromkeys` keeps the first of each path, where a set and a list were kept in step; `recorded` reads the events.
- 14: what makes a line a path is one function.
- 16: the body says which events it yields.

## done criteria

The committed record of the repair is what a run writes.

## notes

The function keeps its name, because the record holds it in the name of the body.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, and the one line that calls it.
