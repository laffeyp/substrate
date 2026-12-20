---
id: 272
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 272 — a repair reads its inputs by type

## scope

The two bodies of `repair.py` read their inputs as the events they come from, where each field was read from a dict with a default. Both functions return the body itself. The clone an edit is tried in is made, used and removed by one function.

## prerequisites

- 014, 163 (change the imports of these files)
- 164 (writes `BestOfN`, its type `Body`, and the call in the test)
- 161 (writes `example_topologies/recorded_events.py`)
- 184 (leaves `tests/support/model_call_stubs.py` as this card uses it)
- 262 (writes the fixture `git_repository`)
- 266 (changes the applier)
- 271 (changes `assemble.py`)

## context_files

- `../standards/python-form.md`, rules 12, 16, 19, 20 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/solver/repair.py`, `research/swebench/solver/applier.py`
- `research/swebench/solver/assemble.py`, its two calls of `repair.py`
- `example_topologies/best_of_n/topology.py`, `example_topologies/recorded_events.py`
- `research/tests/swebench/solver/test_swebench_repair.py`
- `tests/support/model_call_stubs.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The bodies keep their qualified names, `repair_drafter_factory.<locals>.draft` and `repair_validate_factory.<locals>.validate`, and their events and their order, so the committed record does not change.
- The verdicts of one round are recorded in the order of their slots.
- An input with no `edit_context` takes the one given to the factory.
- A validator that fails lets the next slot go on.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solver/repair.py`
- `research/tests/swebench/solver/test_swebench_repair.py`
- `research/swebench/solver/assemble.py`, two lines

### Edits

1. **`research/swebench/solver/repair.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The repair phase: a model drafts SEARCH/REPLACE edits and the applier validates each one."""

from __future__ import annotations

import asyncio
import subprocess
import tempfile
from collections import defaultdict
from collections.abc import AsyncIterator, Sequence

from msgspec import Struct, convert

from example_topologies.best_of_n import Body, Candidate, Verdict
from research.swebench.solver.applier import ApplyResult, apply_candidate
from research.swebench.solver.records import AppliedPatch
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder


class RepairDraft(Struct, frozen=True):
    round: int
    slot: int
    context: str
    edit_context: str = ""


def build_repair_prompt(spec: str, edit_context: str, failures: str) -> str:
    parts = [
        "Fix the issue below by emitting SEARCH/REPLACE edits against the given files.",
        "",
        "## issue",
        spec,
        "",
        "## files and edit locations",
        edit_context,
        "",
        "Emit one or more blocks in EXACTLY this format (each marker on its own line):",
        "# path: <relative/path>",
        "<<<<<<< SEARCH",
        "<exact current lines to find>",
        "=======",
        "<replacement lines>",
        ">>>>>>> REPLACE",
        "The SEARCH text must match the file's CURRENT content exactly, as whole lines.",
    ]
    if failures:
        parts += ["", "## a PRIOR attempt failed to apply — correct it:", failures]
    return "\n".join(parts)


def repair_drafter_factory(
    responders: Sequence[Responder], spec: str, edit_context: str = ""
) -> Body:
    async def draft(given: dict[str, object]) -> AsyncIterator[ModelUsage | Candidate]:
        asked = convert(given, RepairDraft)
        prompt = build_repair_prompt(spec, asked.edit_context or edit_context, asked.context)
        responder = responders[asked.slot % len(responders)]
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield Candidate(round=asked.round, slot=asked.slot, response=reply.text)

    return draft


def repair_validate_factory(base_checkout: str) -> Body:
    judged: defaultdict[tuple[int, int], asyncio.Event] = defaultdict(asyncio.Event)

    async def validate(given: dict[str, object]) -> AsyncIterator[Verdict | AppliedPatch]:
        candidate = convert(given, Candidate)
        try:
            result = await asyncio.to_thread(_apply_to_a_clone, candidate, base_checkout)
            if candidate.slot > 0:
                await judged[candidate.round, candidate.slot - 1].wait()
            yield Verdict(
                round=candidate.round,
                slot=candidate.slot,
                passed=result.applied,
                returncode=0 if result.applied else 1,
                summary=result.error or "applied",
            )
            if result.applied:
                yield AppliedPatch(
                    round=candidate.round,
                    slot=candidate.slot,
                    model_patch=result.model_patch,
                    creates_file=result.creates_file,
                )
        finally:
            judged[candidate.round, candidate.slot].set()

    return validate


def _apply_to_a_clone(candidate: Candidate, base_checkout: str) -> ApplyResult:
    with tempfile.TemporaryDirectory(
        prefix=f"swebench-r{candidate.round}s{candidate.slot}-", ignore_cleanup_errors=True
    ) as clone:
        subprocess.run(
            ["git", "clone", "--quiet", "--local", base_checkout, clone],
            check=True,
            capture_output=True,
        )
        return apply_candidate(candidate.response, clone)
```

2. **`research/swebench/solver/assemble.py`**. Old:

```python
        draft_body=repair_drafter_factory(responders, spec=issue)(),
        validate_body=repair_validate_factory(base_checkout)(),
```

New:

```python
        draft_body=repair_drafter_factory(responders, spec=issue),
        validate_body=repair_validate_factory(base_checkout),
```

3. **`research/tests/swebench/solver/test_swebench_repair.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the repair loop: a drafted edit is applied to a clone, and a failed edit is corrected."""

from pathlib import Path

import pytest

from example_topologies.best_of_n import BestOfN, Candidate, Solved, Verdict
from example_topologies.recorded_events import recorded
from research.swebench.solver.records import AppliedPatch
from research.swebench.solver.repair import repair_drafter_factory, repair_validate_factory
from substrate import Initial, Topology
from tests.support.model_call_stubs import Remembers, Says

_FIX = "# path: m.py\n<<<<<<< SEARCH\n    return x\n=======\n    return x + 1\n>>>>>>> REPLACE\n"
_BAD = "# path: m.py\n<<<<<<< SEARCH\n    return NOPE\n=======\n    return x + 1\n>>>>>>> REPLACE\n"


class _Corrects:
    async def respond(self, request):
        text = _FIX if "PRIOR attempt failed" in request.prompt else _BAD
        return await Says(text).respond(request)


@pytest.fixture
def checkout(git_repository) -> Path:
    return git_repository({"m.py": b"def f(x):\n    return x\n"})


async def _repair(root: Path, checkout: Path, *responders, n: int = 1, max_rounds: int = 1):
    rounds = BestOfN(
        n=n,
        max_rounds=max_rounds,
        draft_body=repair_drafter_factory(
            responders, spec="make f add 1", edit_context="m.py: def f"
        ),
        validate_body=repair_validate_factory(str(checkout)),
        validator_emits=(Verdict, AppliedPatch),
    )
    await Topology(initial=(Initial(rounds.producers[0], None),), includes=(rounds,)).run(root)


async def test_repair_applies_and_emits_applied_patch(tmp_path, checkout):
    await _repair(tmp_path / "run", checkout, Says(_FIX))

    (applied,) = recorded(tmp_path / "run", AppliedPatch)
    assert "+    return x + 1" in applied.model_patch
    assert applied.creates_file is False
    assert recorded(tmp_path / "run", Solved) == [Solved(round=1, slot=0)]
    assert (checkout / "m.py").read_text() == "def f(x):\n    return x\n"


async def test_repair_correction_loop_fixes_a_non_applying_edit(tmp_path, checkout):
    await _repair(tmp_path / "run", checkout, _Corrects(), max_rounds=2)

    verdicts = recorded(tmp_path / "run", Verdict)
    assert [verdict.passed for verdict in verdicts] == [False, True]
    assert [patch.round for patch in recorded(tmp_path / "run", AppliedPatch)] == [2]
    assert recorded(tmp_path / "run", Solved) == [Solved(round=2, slot=0)]


async def test_a_draft_is_asked_for_with_the_issue_and_the_files(tmp_path, checkout):
    model = Remembers(_FIX)

    await _repair(tmp_path / "run", checkout, model)

    (request,) = model.requests
    assert "make f add 1" in request.prompt
    assert "m.py: def f" in request.prompt


async def test_the_verdicts_of_a_round_come_in_the_order_of_their_slots(tmp_path, checkout):
    await _repair(tmp_path / "run", checkout, Says(_BAD), Says(_FIX), Says(_FIX), n=3)

    verdicts = recorded(tmp_path / "run", Verdict)
    assert [(verdict.slot, verdict.passed) for verdict in verdicts] == [
        (0, False),
        (1, True),
        (2, True),
    ]
    drafted = {
        candidate.slot: candidate.response for candidate in recorded(tmp_path / "run", Candidate)
    }
    assert drafted == {0: _BAD, 1: _FIX, 2: _FIX}
```

### Content assertions

- `sh -c '! grep -nE "Any|lambda|hasattr" research/swebench/solver/repair.py'`
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py swebench_repair` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/solver research/tests/swebench/solver/test_swebench_repair.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/solver research/tests/swebench/solver/test_swebench_repair.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/solver/repair.py research/tests/swebench/solver/test_swebench_repair.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/solver` returns 0

## observation contract

The tests run the loop on a real git checkout and read the record. The repair topology is run again and compared with its committed record.

## rules

- 12: `defaultdict` makes the event of each slot, `TemporaryDirectory` the clone, and `Candidate` is the type of the validator's input.
- 16: a missing field is an error now, where it was read as slot 0 of round 1. A Trigger always gives it.
- 19: the clone is removed by its `with`.

## done criteria

The committed record of the repair is what a run writes.

## notes

The clone and the edit run in one thread, where each had its own. If the run is cancelled between them, the thread removes the clone itself.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, and the two lines that call it.
