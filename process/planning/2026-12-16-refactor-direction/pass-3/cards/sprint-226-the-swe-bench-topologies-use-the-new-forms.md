---
id: 226
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 226 — the SWE-bench topologies use the new forms

## scope

`research/swebench/solver/assemble.py` takes its loop from `best_of_n_topology` and reads its Views as `kind_buffer`s of typed events. `research/swebench/solve_and_grade.py` includes the repair Topology where it took it apart as a Fragment.

## prerequisites

- 071 (`kind_buffer`)
- 154 (lets a Topology include others)
- 223, 224 (give `best_of_n_topology` and the typed `VERDICTS`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/solver/assemble.py`
- `research/swebench/solver/records.py`
- `research/swebench/solve_and_grade.py`
- `src/substrate/topologies/best_of_n/topology.py`
- `src/substrate/topology/topology.py`

## signal contract

### Emits

- none — no kind and no field is added; the notes give one change of order

### Consumes

- the files under `context_files`

### Invariants

- The parts of the repair Topology and their order do not change, and neither does its committed record.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solver/assemble.py`
- `research/swebench/solve_and_grade.py`

### Edits

**`research/swebench/solver/assemble.py`**, lines 22–87. Old:

```python
from substrate import (
    Ctx,
    Initial,
    KindBuffer,
    PerEvent,
    Producer,
    Topology,
    Trigger,
    View,
    any_of,
    quiescence,
    threshold_count,
)
from substrate.models.model_call import ModelUsage, Responder
from substrate.topologies.best_of_n import best_of_n_fragment
from substrate.topologies.best_of_n.contracts import Exhausted, Solved, Verdict

_Factory = Callable[[], Any]


_VIEW_APPLIED = "applied"
_VIEW_EDIT_LOCATIONS = "edit_locations"
_VIEW_SOLVED = "solved"
_VIEW_VERDICTS = "verdicts"


class _Kind(StrEnum):
    LOCALIZER = "localizer"
    SELECTOR = "selector"
    OUTCOME = "outcome"


class _Trig(StrEnum):
    SEED = "seed"
    SELECTOR = "selector"
    OUTCOME_OK = "outcome-ok"
    OUTCOME_FAIL = "outcome-fail"


_EDIT_LOCATIONS: View[tuple[dict[str, Any], ...]] = View(
    _VIEW_EDIT_LOCATIONS, lambda: KindBuffer("EditLocations"), lambda raw: tuple(raw)
)
_APPLIED: View[tuple[dict[str, Any], ...]] = View(
    _VIEW_APPLIED, lambda: KindBuffer("AppliedPatch"), lambda raw: tuple(raw)
)
_SOLVED: View[tuple[dict[str, Any], ...]] = View(
    _VIEW_SOLVED, lambda: KindBuffer("Solved"), lambda raw: tuple(raw)
)
_VERDICTS: View[tuple[dict[str, Any], ...]] = View(
    _VIEW_VERDICTS, lambda: KindBuffer("Verdict"), lambda raw: tuple(raw)
)


def _round_applied_decl(c: Ctx[Any], rnd: int) -> list[dict[str, Any]]:
    return [a for a in c[_APPLIED] if int(a["round"]) == rnd]


def _outcome_input_decl(c: Ctx[Any], *, is_selected: bool, slot: int) -> dict[str, Any]:
    el = c[_EDIT_LOCATIONS]
    return {
        "is_selected": is_selected,
        "slot": slot,
        "localized": len(el[-1]["targets"]) if el else 0,
        "drafted": len(c[_VERDICTS]),
        "applied": len(c[_APPLIED]),
    }
```

New:

```python
from substrate import (
    Ctx,
    Initial,
    PerEvent,
    Producer,
    Topology,
    Trigger,
    any_of,
    kind_buffer,
    quiescence,
    threshold_count,
)
from substrate.models.model_call import ModelUsage, Responder
from substrate.topologies.best_of_n import best_of_n_topology
from substrate.topologies.best_of_n.contracts import Exhausted, Solved, Verdict
from substrate.topologies.best_of_n.topology import VERDICTS

_Factory = Callable[[], Any]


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


_EDIT_LOCATIONS = kind_buffer(EditLocations, _ViewName.EDIT_LOCATIONS)
_APPLIED = kind_buffer(AppliedPatch, _ViewName.APPLIED)
_SOLVED = kind_buffer(Solved, _ViewName.SOLVED)


def _latest_targets(c: Ctx[Any]) -> tuple[str, ...]:
    located = c[_EDIT_LOCATIONS]
    return located[-1].targets if located else ()


def _applied_in_round(c: Ctx[Any], number: int) -> list[AppliedPatch]:
    return [patch for patch in c[_APPLIED] if patch.round == number]


def _outcome_input(c: Ctx[Any], *, is_selected: bool, slot: int) -> dict[str, Any]:
    return {
        "is_selected": is_selected,
        "slot": slot,
        "localized": len(_latest_targets(c)),
        "drafted": len(c[VERDICTS]),
        "applied": len(c[_APPLIED]),
    }
```

**`research/swebench/solver/assemble.py`**, lines 194–208 before the edit above. Old:

```python
    frag = best_of_n_fragment(
        n=n,
        max_rounds=max_rounds,
        draft_body=repair_drafter_factory(responders, spec=issue)(),
        validate_body=repair_validate_factory(base_checkout)(),
        validator_emits=(Verdict, AppliedPatch),
        deterministic=False,
        draft_input_extra=lambda c: {
            "edit_context": _build_edit_context(
                base_checkout,
                tuple(c[_EDIT_LOCATIONS][-1]["targets"]) if c[_EDIT_LOCATIONS] else (),
            ),
        },
    )
    seeder = frag.producers[0]
```

New:

```python
    rounds = best_of_n_topology(
        n=n,
        max_rounds=max_rounds,
        draft_body=repair_drafter_factory(responders, spec=issue)(),
        validate_body=repair_validate_factory(base_checkout)(),
        validator_emits=(Verdict, AppliedPatch),
        deterministic=False,
        draft_input_extra=lambda c: {
            "edit_context": _build_edit_context(base_checkout, _latest_targets(c)),
        },
    )
    seeder = rounds.producers[0]
```

**`research/swebench/solver/assemble.py`**, lines 226–252 before the edits above. Old:

```python
    selector_trigger: Trigger[Solved, Any] = Trigger(
        on=Solved,
        start=selector,
        input=lambda c: {"slot": c.event.slot, "applied": _round_applied_decl(c, c.event.round)},
        policy=PerEvent(),
        name=_Trig.SELECTOR,
    )
    outcome_ok: Trigger[SelectedPatch, Any] = Trigger(
        on=SelectedPatch,
        start=outcome,
        input=lambda c: _outcome_input_decl(c, is_selected=True, slot=int(c.event.slot)),
        policy=PerEvent(),
        name=_Trig.OUTCOME_OK,
    )
    outcome_fail: Trigger[Exhausted, Any] = Trigger(
        on=Exhausted,
        start=outcome,
        input=lambda c: _outcome_input_decl(c, is_selected=False, slot=-1),
        policy=PerEvent(),
        name=_Trig.OUTCOME_FAIL,
    )

    return Topology(
        producers=(localizer, *frag.producers, selector, outcome),
        views=(_EDIT_LOCATIONS, _APPLIED, _SOLVED, *frag.views),
        triggers=(seed_trigger, *frag.triggers, selector_trigger, outcome_ok, outcome_fail),
        initial=(Initial(localizer, None),),
```

New:

```python
    selector_trigger: Trigger[Solved, Any] = Trigger(
        on=Solved,
        start=selector,
        input=lambda c: {"slot": c.event.slot, "applied": _applied_in_round(c, c.event.round)},
        policy=PerEvent(),
        name=_Trig.SELECTOR,
    )
    outcome_ok: Trigger[SelectedPatch, Any] = Trigger(
        on=SelectedPatch,
        start=outcome,
        input=lambda c: _outcome_input(c, is_selected=True, slot=c.event.slot),
        policy=PerEvent(),
        name=_Trig.OUTCOME_OK,
    )
    outcome_fail: Trigger[Exhausted, Any] = Trigger(
        on=Exhausted,
        start=outcome,
        input=lambda c: _outcome_input(c, is_selected=False, slot=-1),
        policy=PerEvent(),
        name=_Trig.OUTCOME_FAIL,
    )

    return Topology(
        producers=(localizer, *rounds.producers, selector, outcome),
        views=(_EDIT_LOCATIONS, _APPLIED, _SOLVED, *rounds.views),
        triggers=(seed_trigger, *rounds.triggers, selector_trigger, outcome_ok, outcome_fail),
        initial=(Initial(localizer, None),),
```

**`research/swebench/solve_and_grade.py`**, lines 47–68. Old:

```python
    frag = repair.as_fragment()
    grader, grade = grade_piece(
        instance_id=instance_id,
        dataset_name=dataset_name,
        model_name=model_name,
        run_id=run_id,
        report_dir=report_dir,
        timeout_seconds=grade_timeout_seconds,
        split=split,
        namespace=namespace,
    )
    return Topology(
        producers=(*frag.producers, grader),
        views=frag.views,
        triggers=(*frag.triggers, grade),
        routes=frag.routes,
        initial=repair.initial,
        termination=any_of(
            threshold_count("GradeResult", 1),
            quiescence(),
        ),
    )
```

New:

```python
    grader, grade = grade_piece(
        instance_id=instance_id,
        dataset_name=dataset_name,
        model_name=model_name,
        run_id=run_id,
        report_dir=report_dir,
        timeout_seconds=grade_timeout_seconds,
        split=split,
        namespace=namespace,
    )
    return Topology(
        producers=(grader,),
        triggers=(grade,),
        initial=repair.initial,
        termination=any_of(
            threshold_count("GradeResult", 1),
            quiescence(),
        ),
        includes=(repair,),
    )
```

### Content assertions

- `sh -c '! grep -nE "KindBuffer|fragment|frag\b|_decl\b" research/swebench/solver/assemble.py research/swebench/solve_and_grade.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/solver/assemble.py research/swebench/solve_and_grade.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/solver/assemble.py research/swebench/solve_and_grade.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/solver research/tests/swebench/test_solve_and_grade_topology.py research/tests/swebench/test_solve_and_grade_arm_and_suite.py research/tests/swebench/test_assay_swebench_matrix.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None beyond the tests and the record `swebench_repair`, which the last command runs again and compares.

## rules

- 12: the loop's own `VERDICTS` is read, where a second View of the same name was declared; what targets were found last is worked out in one function, where two places did it.
- 16: the Views give `EditLocations` and `AppliedPatch`, and their fields are read by name.
- 17: a name says what the function gives, not that it is declared.

## done criteria

Neither file names a `Fragment` or a projection class, and the committed record does not change.

## notes

**The repair Topology lists the loop's parts in place and does not include it.** Included parts come after a Topology's own, and the recorded description lists Producers and Triggers in order, so `includes` would change the committed record for nothing.

**The grading Topology includes the repair.** The grader and its Trigger now stand before the repair's in its description. A `SelectedPatch` starts both the grader and the repair's `outcome`, so the record of such a run now holds the grader's `TriggerFired` first. The run ends on the `GradeResult`, as before, and no record of this Topology is committed.

The recorded inputs are the same: the canonical form of an `AppliedPatch` is the payload it was recorded with.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
