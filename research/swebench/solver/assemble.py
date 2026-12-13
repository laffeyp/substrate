# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""ASSEMBLE — the swebench_solver topology: LOCALIZE -> best-of-N REPAIR -> emit the first patch
that applied, one event-sourced graph that ends on a RepairSummary.

Composes the shared `best_of_n_fragment` (drafter, validator, judge, seeder and their Triggers) with
the swebench phase factories (localizer, repair drafter/validator) and the post-loop selector and
outcome. LOCALIZE seeds the loop (the seeder fires on EditLocations rather than as an Initial), and
SELECT runs after the loop's Solved.

  localizer(initial) -EditLocations-> seed -> [best-of-N: drafter -> validator(applier) -> judge]
  -Solved-> selector(first applied patch) -SelectedPatch-> outcome -RepairSummary
"""

from __future__ import annotations

import os
from collections.abc import AsyncIterator, Callable
from enum import StrEnum
from typing import Any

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
from substrate.agents.model_call import ModelUsage, Responder
from substrate.agents.patterns.best_of_n import best_of_n_fragment
from substrate.agents.patterns.best_of_n.contracts import Exhausted, Solved, Verdict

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


def _build_edit_context(base_checkout: str, targets: tuple[str, ...]) -> str:
    _PER_FILE_CAP = 15_000
    _TOTAL_CAP = 60_000

    seen: set[str] = set()
    parts: list[str] = []
    used = 0
    dropped = 0
    for t in targets:
        path = t.split("::")[0].split(":")[0]
        if path in seen:
            continue
        seen.add(path)
        if used >= _TOTAL_CAP:
            dropped += 1
            continue
        full = os.path.join(base_checkout, path)
        try:
            with open(full, encoding="utf-8", errors="replace") as fh:
                content = fh.read()
        except OSError:
            content = "(file not found)"
        original_size = len(content)
        if original_size > _PER_FILE_CAP:
            content = (
                content[:_PER_FILE_CAP]
                + f"\n# ... [truncated at {_PER_FILE_CAP} of {original_size} bytes]"
            )
        used += len(content)
        parts.append(f"# path: {path}\n```\n{content}\n```")
    if dropped:
        parts.append(f"# ... [omitted {dropped} later file(s): edit-context budget exhausted]")
    return "\n\n".join(parts)


def _first_patch_selector_factory() -> _Factory:

    async def select(inp: Any) -> AsyncIterator[SelectedPatch]:
        slot = int(inp.get("slot", 0)) if hasattr(inp, "get") else 0
        applied = list(inp.get("applied", [])) if hasattr(inp, "get") else []
        chosen = next(
            (a for a in applied if int(a["slot"]) == slot), applied[0] if applied else None
        )
        if chosen is not None:
            yield SelectedPatch(
                slot=int(chosen["slot"]),
                model_patch=str(chosen["model_patch"]),
                reason="first-applyable",
            )

    return lambda: select


def _outcome_factory() -> _Factory:

    async def outcome(inp: Any) -> AsyncIterator[RepairSummary]:
        is_selected = bool(inp.get("is_selected", False)) if hasattr(inp, "get") else False
        localized = int(inp.get("localized", 0)) if hasattr(inp, "get") else 0
        drafted = int(inp.get("drafted", 0)) if hasattr(inp, "get") else 0
        applied = int(inp.get("applied", 0)) if hasattr(inp, "get") else 0
        slot = int(inp.get("slot", -1)) if hasattr(inp, "get") else -1
        if is_selected:
            oc, sel = RepairOutcome.SELECTED, slot
        elif localized == 0:
            oc, sel = RepairOutcome.NO_LOCALIZATION, -1
        else:
            oc, sel = RepairOutcome.NO_APPLICABLE_EDIT, -1
        yield RepairSummary(
            outcome=oc, localized=localized, drafted=drafted, applied=applied, selected_slot=sel
        )

    return lambda: outcome


def swebench_repair_topology(
    *,
    responders: list[Responder] | None = None,
    base_checkout: str,
    issue: str,
    repo_skeleton: str,
    known_files: set[str],
    n: int = 3,
    max_rounds: int = 2,
    top_k: int = 5,
    firewall_instance: Any = None,
) -> Topology:
    if responders is None:
        from substrate.agents.deterministic_responder import DeterministicResponder

        responders = [DeterministicResponder(seed=i) for i in range(n)]
    if firewall_instance is not None:
        from research.swebench.solver.firewall import FirewallViolation, firewall_check

        ok, reason = firewall_check(firewall_instance)
        if not ok:
            raise FirewallViolation(str(firewall_instance.get("instance_id", "?")), reason)

    localizer: Producer[Any, Any] = Producer(
        localizer_factory(responders[0], issue, repo_skeleton, known_files, top_k=top_k)(),
        (SuspectFiles, EditLocations, ModelUsage),
        name=_Kind.LOCALIZER,
        deterministic=False,
    )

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

    selector: Producer[Any, Any] = Producer(
        _first_patch_selector_factory()(),
        (SelectedPatch,),
        name=_Kind.SELECTOR,
        deterministic=True,
    )
    outcome: Producer[Any, Any] = Producer(
        _outcome_factory()(),
        (RepairSummary,),
        name=_Kind.OUTCOME,
        deterministic=True,
    )

    seed_trigger: Trigger[EditLocations, Any] = Trigger(
        on=EditLocations, start=seeder, input=lambda c: None, policy=PerEvent(), name=_Trig.SEED
    )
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
        termination=any_of(
            threshold_count("RepairSummary", 1),
            quiescence(),
        ),
    )
