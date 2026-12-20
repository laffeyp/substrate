---
id: 274
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 274 — the repair is a named class

## scope

`swebench_repair_topology` becomes the class `SwebenchRepair(Topology)`, with every parameter the function takes. Its selector and its outcome read their inputs by type, and the text a drafter sees of the files is built by named steps. Every caller of the function calls the class.

## prerequisites

- 163, 164 (change the imports and the call of `BestOfN` in `assemble.py`)
- 262 (writes the fixture `git_repository`)
- 265 (writes `refuse_unscreened`)
- 271, 272 (change `assemble.py`)
- 273 (leaves the caller `ci_configuration.py`)
- 243 (rewrites `research/scripts/flask_solve.py` and `solve_instance.py`, whose calls the command renames)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/RUNBOOK.md`, "How a Topology is written"
- `research/swebench/solver/assemble.py`, as card 272 leaves it
- `research/swebench/solver/records.py`, `firewall.py`, `localize.py`, `repair.py`
- `example_topologies/best_of_n/topology.py`
- `research/tests/swebench/solver/test_swebench_solver.py`, `test_swebench_repair_topology_dual_mode.py`
- `tests/support/model_call_stubs.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The function takes `responders`, `base_checkout`, `issue`, `repo_skeleton`, `known_files`, `n`, `max_rounds`, `top_k` and `firewall_instance`, all by name, and the class has every one, with the same defaults. Without responders it makes deterministic ones.
- The Producers, Views and Triggers keep their names and their order, and the bodies their qualified names, so the committed record does not change.
- The text of the files is the same, letter for letter: a file is cut at 15,000 characters, and after 60,000 the files left are counted and not shown.
- The patch selected is that of the solved slot, or the first that applied.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solver/assemble.py`
- `research/tests/swebench/solver/test_swebench_solver.py`
- every caller in `research/`, by the command of step 2

### Edits

1. **`research/swebench/solver/assemble.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The SWE-bench repair topology: localize, draft edits, apply them, and select one that applied."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable, Mapping, Sequence
from enum import StrEnum
from pathlib import Path
from typing import Any

from msgspec import Struct, convert

from example_topologies.best_of_n import VERDICTS, BestOfN, Exhausted, Solved, Verdict
from research.swebench.solver.firewall import refuse_unscreened
from research.swebench.solver.localize import localizer_factory
from research.swebench.solver.records import (
    AppliedPatch,
    EditLocations,
    RepairOutcome,
    RepairSummary,
    SelectedPatch,
    SuspectFiles,
)
from research.swebench.solver.repair import repair_drafter_factory, repair_validate_factory
from substrate import (
    Ctx,
    Initial,
    Producer,
    Topology,
    Trigger,
    any_of,
    kind_buffer,
    quiescence,
    threshold_count,
)
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import ModelUsage, Responder

_FILE_CAP = 15_000
_CONTEXT_CAP = 60_000
_NO_SLOT = -1


class _ViewName(StrEnum):
    APPLIED = "applied"
    EDIT_LOCATIONS = "edit_locations"
    SOLVED = "solved"


class _Kind(StrEnum):
    LOCALIZER = "localizer"
    SELECTOR = "selector"
    OUTCOME = "outcome"


class _Trig(StrEnum):
    SEED = "seed"
    SELECTOR = "selector"
    OUTCOME_OK = "outcome-ok"
    OUTCOME_FAIL = "outcome-fail"


class _Selection(Struct, frozen=True):
    slot: int
    applied: tuple[AppliedPatch, ...]


class _Tally(Struct, frozen=True):
    is_selected: bool
    slot: int
    localized: int
    drafted: int
    applied: int


_EDIT_LOCATIONS = kind_buffer(EditLocations, _ViewName.EDIT_LOCATIONS)
_APPLIED = kind_buffer(AppliedPatch, _ViewName.APPLIED)
_SOLVED = kind_buffer(Solved, _ViewName.SOLVED)


class SwebenchRepair(Topology):
    def __init__(
        self,
        *,
        responders: Sequence[Responder] | None = None,
        base_checkout: str,
        issue: str,
        repo_skeleton: str,
        known_files: set[str],
        n: int = 3,
        max_rounds: int = 2,
        top_k: int = 5,
        firewall_instance: Mapping[str, Any] | None = None,
    ) -> None:
        if firewall_instance is not None:
            refuse_unscreened(firewall_instance)
        models = _stand_ins(n) if responders is None else responders
        localizer: Producer[Any, Any] = Producer(
            localizer_factory(models[0], issue, repo_skeleton, known_files, top_k=top_k),
            (SuspectFiles, EditLocations, ModelUsage),
            name=_Kind.LOCALIZER,
            deterministic=False,
        )
        rounds = BestOfN(
            n=n,
            max_rounds=max_rounds,
            draft_body=repair_drafter_factory(models, spec=issue),
            validate_body=repair_validate_factory(base_checkout),
            validator_emits=(Verdict, AppliedPatch),
            draft_input_extra=lambda context: {
                "edit_context": _edit_context(Path(base_checkout), _latest_targets(context))
            },
        )
        selector: Producer[Any, Any] = Producer(
            _first_patch_selector_factory(),
            (SelectedPatch,),
            name=_Kind.SELECTOR,
            deterministic=True,
        )
        outcome: Producer[Any, Any] = Producer(
            _outcome_factory(), (RepairSummary,), name=_Kind.OUTCOME, deterministic=True
        )
        super().__init__(
            producers=(localizer, *rounds.producers, selector, outcome),
            views=(_EDIT_LOCATIONS, _APPLIED, _SOLVED, *rounds.views),
            triggers=(
                Trigger(
                    on=EditLocations,
                    start=rounds.producers[0],
                    input=lambda _context: None,
                    name=_Trig.SEED,
                ),
                *rounds.triggers,
                Trigger(on=Solved, start=selector, input=_selection, name=_Trig.SELECTOR),
                Trigger(
                    on=SelectedPatch,
                    start=outcome,
                    input=lambda context: _tally(
                        context, is_selected=True, slot=context.event.slot
                    ),
                    name=_Trig.OUTCOME_OK,
                ),
                Trigger(
                    on=Exhausted,
                    start=outcome,
                    input=lambda context: _tally(context, is_selected=False, slot=_NO_SLOT),
                    name=_Trig.OUTCOME_FAIL,
                ),
            ),
            initial=(Initial(localizer, None),),
            termination=any_of(threshold_count(RepairSummary.__name__, 1), quiescence()),
        )


def _stand_ins(n: int) -> list[Responder]:
    return [DeterministicResponder(seed=slot) for slot in range(n)]


def _latest_targets(context: Ctx[Any]) -> tuple[str, ...]:
    located = context[_EDIT_LOCATIONS]
    return located[-1].targets if located else ()


def _selection(context: Ctx[Solved]) -> dict[str, object]:
    solved = context.event
    applied = [patch for patch in context[_APPLIED] if patch.round == solved.round]
    return {"slot": solved.slot, "applied": applied}


def _tally(context: Ctx[Any], *, is_selected: bool, slot: int) -> dict[str, object]:
    return {
        "is_selected": is_selected,
        "slot": slot,
        "localized": len(_latest_targets(context)),
        "drafted": len(context[VERDICTS]),
        "applied": len(context[_APPLIED]),
    }


def _edit_context(checkout: Path, targets: tuple[str, ...]) -> str:
    parts: list[str] = []
    used = 0
    omitted = 0
    for path in dict.fromkeys(target.split("::")[0].split(":")[0] for target in targets):
        if used >= _CONTEXT_CAP:
            omitted += 1
            continue
        shown = _shown_content(checkout / path)
        used += len(shown)
        parts.append(f"# path: {path}\n```\n{shown}\n```")
    if omitted:
        parts.append(f"# ... [omitted {omitted} later file(s): edit-context budget exhausted]")
    return "\n\n".join(parts)


def _shown_content(path: Path) -> str:
    try:
        content = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return "(file not found)"
    if len(content) <= _FILE_CAP:
        return content
    return f"{content[:_FILE_CAP]}\n# ... [truncated at {_FILE_CAP} of {len(content)} bytes]"


def _first_patch_selector_factory() -> Callable[[dict[str, object]], AsyncIterator[SelectedPatch]]:
    async def select(given: dict[str, object]) -> AsyncIterator[SelectedPatch]:
        solved = convert(given, _Selection)
        of_the_slot = (patch for patch in solved.applied if patch.slot == solved.slot)
        chosen = next(of_the_slot, next(iter(solved.applied), None))
        if chosen is not None:
            yield SelectedPatch(
                slot=chosen.slot, model_patch=chosen.model_patch, reason="first-applyable"
            )

    return select


def _outcome_factory() -> Callable[[dict[str, object]], AsyncIterator[RepairSummary]]:
    async def outcome(given: dict[str, object]) -> AsyncIterator[RepairSummary]:
        tally = convert(given, _Tally)
        yield RepairSummary(
            outcome=_outcome_of(tally),
            localized=tally.localized,
            drafted=tally.drafted,
            applied=tally.applied,
            selected_slot=tally.slot if tally.is_selected else _NO_SLOT,
        )

    return outcome


def _outcome_of(tally: _Tally) -> RepairOutcome:
    if tally.is_selected:
        return RepairOutcome.SELECTED
    if tally.localized == 0:
        return RepairOutcome.NO_LOCALIZATION
    return RepairOutcome.NO_APPLICABLE_EDIT
```

2. The callers, from the root of the repository:

```
git grep -lz 'swebench_repair_topology' -- research |
  xargs -0 perl -pi -e 's/\bswebench_repair_topology\b/SwebenchRepair/g'
git diff HEAD --name-only -z --diff-filter=AM -- '*.py' | xargs -0 uv run --locked --extra dev --python 3.12 ruff format
```

3. **`research/tests/swebench/solver/test_swebench_solver.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the SWE-bench repair topology's outcomes and model failures on a fixture repository."""

from pathlib import Path

import pytest

from example_topologies.recorded_events import recorded
from research.swebench.solver.assemble import SwebenchRepair
from research.swebench.solver.firewall import FirewallViolationError
from research.swebench.solver.records import (
    Candidate,
    RepairOutcome,
    RepairSummary,
    SelectedPatch,
    SuspectFiles,
)
from substrate import read_record
from substrate.event.kinds import PRODUCER_FAILED
from tests.support.model_call_stubs import Raises, Remembers, Says

_FIX = "# path: m.py\n<<<<<<< SEARCH\n    return x\n=======\n    return x + 1\n>>>>>>> REPLACE\n"
_BAD = "# path: m.py\n<<<<<<< SEARCH\nNOPE NOT IN FILE\n=======\nx\n>>>>>>> REPLACE\n"


class _Model:
    def __init__(self, located, drafted):
        self._located = located
        self._drafted = drafted

    async def respond(self, request):
        is_localizing = "suspect file" in request.prompt
        return await (self._located if is_localizing else self._drafted).respond(request)


@pytest.fixture
def checkout(git_repository) -> Path:
    return git_repository({"m.py": b"def f(x):\n    return x\n", "README.md": b"a fixture\n"})


async def _repair(checkout: Path, root: Path, model=None, **options) -> Path:
    repair = SwebenchRepair(
        responders=None if model is None else [model, model],
        base_checkout=str(checkout),
        issue="make f(x) return x + 1",
        repo_skeleton="m.py\nREADME.md",
        known_files={"m.py", "README.md"},
        n=2,
        max_rounds=1,
        **options,
    )
    await repair.run(root)
    return root


def _failures(record: Path) -> list[str]:
    return [
        frame["payload"]["producer"]["kind"]
        for frame in read_record(record)
        if frame["kind"] == PRODUCER_FAILED
    ]


async def test_an_edit_that_applies_is_selected(tmp_path, checkout):
    record = await _repair(checkout, tmp_path / "run", _Model(Says("m.py\n"), Says(_FIX)))

    (selected,) = recorded(record, SelectedPatch)
    (summary,) = recorded(record, RepairSummary)
    assert "+    return x + 1" in selected.model_patch
    assert summary.outcome is RepairOutcome.SELECTED
    assert summary.selected_slot == selected.slot
    assert summary.applied >= 1
    assert summary.localized == 1


async def test_an_edit_that_does_not_apply_selects_nothing(tmp_path, checkout):
    record = await _repair(checkout, tmp_path / "run", _Model(Says("m.py\n"), Says(_BAD)))

    assert recorded(record, RepairSummary) == [
        RepairSummary(
            outcome=RepairOutcome.NO_APPLICABLE_EDIT,
            localized=1,
            drafted=2,
            applied=0,
            selected_slot=-1,
        )
    ]
    assert recorded(record, SelectedPatch) == []


async def test_no_suspect_file_is_an_outcome_of_its_own(tmp_path, checkout):
    model = _Model(Says("no idea which file\n"), Says(_BAD))

    record = await _repair(checkout, tmp_path / "run", model)

    (summary,) = recorded(record, RepairSummary)
    assert summary.outcome is RepairOutcome.NO_LOCALIZATION
    assert summary.localized == 0


async def test_without_responders_the_repair_runs_on_stand_ins(tmp_path, checkout):
    record = await _repair(checkout, tmp_path / "run")

    assert len(recorded(record, Candidate)) == 2
    assert len(recorded(record, RepairSummary)) == 1


async def test_a_drafter_is_shown_the_suspect_files_and_is_told_when_they_are_cut(
    tmp_path, git_repository
):
    checkout = git_repository({"m.py": b"def f(x):\n    return x\n", "README.md": b"#" * 15_001})
    drafter = Remembers(_FIX)

    await _repair(checkout, tmp_path / "run", _Model(Says("m.py\nREADME.md\n"), drafter))

    prompt = drafter.requests[0].prompt
    assert "# path: m.py\n```\ndef f(x):\n    return x\n\n```" in prompt
    assert "# ... [truncated at 15000 of 15001 bytes]" in prompt


async def test_drafter_model_error_records_producer_failed(tmp_path, checkout):
    record = await _repair(checkout, tmp_path / "run", _Model(Says("m.py\n"), Raises()))

    assert _failures(record) == ["drafter", "drafter"]
    assert recorded(record, SelectedPatch) == []


async def test_localizer_model_error_records_producer_failed(tmp_path, checkout):
    record = await _repair(checkout, tmp_path / "run", _Model(Raises(), Raises()))

    assert _failures(record) == ["localizer"]
    assert recorded(record, SuspectFiles) == []
    assert recorded(record, SelectedPatch) == []


async def test_a_leaking_instance_is_refused_before_the_run(tmp_path, checkout):
    leaking = {"instance_id": "a__a-1", "FAIL_TO_PASS": ["tests/test_x.py::test_y"]}

    with pytest.raises(FirewallViolationError, match="a__a-1"):
        await _repair(checkout, tmp_path / "run", firewall_instance=leaking)
```

### Content assertions

- `sh -c '! git grep -n "swebench_repair_topology" -- research'`
- `sh -c '! grep -nE "hasattr|inp\b|^ +(from|import) " research/swebench/solver/assemble.py'`
- The class takes what the function took:

```
uv run --locked --extra dev --python 3.12 python -c '
import inspect
from research.swebench.solver.assemble import SwebenchRepair
taken = {name: given.default for name, given in inspect.signature(SwebenchRepair).parameters.items()}
empty = inspect.Parameter.empty
assert taken == {"responders": None, "base_checkout": empty, "issue": empty, "repo_skeleton": empty,
                 "known_files": empty, "n": 3, "max_rounds": 2, "top_k": 5, "firewall_instance": None}
'
```

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py swebench_repair` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/solver/assemble.py research/tests/swebench/solver/test_swebench_solver.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench tests/scripts/test_gen_topology_records.py` returns 0

## observation contract

The tests run the topology on a real git checkout and read its record. It is run again and compared with its committed record, event for event.

## rules

- 12: `refuse_unscreened` raises the refusal. `BestOfN` is read from its face.
- 14: the files shown, the patch chosen and the outcome told are each one function.
- 15: the class shows its own `__init__`, and every part is built there.
- 16: the two inputs are read as types, where nine fields were read with a default no Trigger leaves out.
- 21: the four stand-ins of the test become one, made of the stubs the tests share.

## done criteria

`SwebenchRepair` is the one name of the repair, and its committed record is what a run writes.

## notes

The name is the function's without the word `topology`, as `BestOfN` and `CodeReview` are.

The parts of `BestOfN` stay listed between the others, and are not given as `includes`: the record holds the Producers in that order.

A Trigger without a policy fires once for each event, which `PerEvent()` said.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, its test and a rename made by one command, one concept.
