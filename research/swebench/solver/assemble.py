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
