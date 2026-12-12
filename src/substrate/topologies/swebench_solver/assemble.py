# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""ASSEMBLE — the swebench_solver topology: LOCALIZE -> best-of-N REPAIR -> emit the first patch that
applied, one event-sourced graph that ends on a RepairSummary.

Composes the shared `best_of_n_fragment` (drafter, validator, judge, seeder and their Triggers) with the
swebench phase factories (localizer, repair drafter/validator) and the post-loop selector and outcome.
LOCALIZE seeds the loop (the seeder fires on EditLocations rather than as an Initial), and SELECT runs
after the loop's Solved.

  localizer(initial) -EditLocations-> seed -> [best-of-N: drafter -> validator(applier) -> judge] -Solved->
  selector(first applied patch) -SelectedPatch-> outcome -RepairSummary
"""

from __future__ import annotations

import os
from collections.abc import AsyncIterator, Callable
from enum import StrEnum
from typing import Any

from substrate.kernel.trigger import PerEvent
from substrate.termination import any_of, threshold_count
from substrate.kernel.termination import quiescence
from substrate.views import KindBuffer
from ...agents.model_call import Responder, ModelUsage
from ...kernel.trigger import Ctx, Trigger
from ...kernel.topology import Initial, Topology
from ...kernel.producer import Producer
from ...kernel.view import View
from ...kernel.names import ViewName
from ..best_of_n import best_of_n_fragment
from ..best_of_n.contracts import Exhausted, Solved, Verdict
from .localize import localizer_factory
from .records import (
    AppliedPatch,
    EditLocations,
    RepairOutcome,
    RepairSummary,
    SelectedPatch,
    SuspectFiles,
)
from .repair import repair_drafter_factory, repair_validate_factory

_Factory = Callable[[], Any]


# view names as module-level string constants so a typo becomes a
# NameError at import time, not a KeyError when the trigger's predicate fires. Sixteen
# `ctx.views["…"]` sites across this file used bare literals — the exact contract-truth gap KIT_DIARY
# finding 33 named (six literals + no static check + only surfaces at run time). Consolidating them
# here also documents the view topology in one place.
_VIEW_APPLIED = "applied"
_VIEW_EDIT_LOCATIONS = "edit_locations"
_VIEW_SOLVED = "solved"
_VIEW_VERDICTS = "verdicts"


# ── declaration (Topology) pieces for swebench_repair ───────────────────────────
# Stage 5 (topology conversion). `swebench_repair_topology` is a frozen `Topology` composing
# `best_of_n_fragment` for the correction loop and declaring its pre-phase (LOCALIZE)
# and post-phase (SELECT + OUTCOME) from typed parts. The loop's four Producer kinds, three
# Trigger ids and `verdicts` View are pinned by the Fragment; swebench's three Producer kinds are
# pinned below (the committed `ci_mode.record` carries them, and a body function's derived name is
# `localize` / `select` / `outcome`, not the record's `localizer` / `selector` / `outcome`). The
# four swebench Triggers (seed, selector, outcome-ok, outcome-fail) derive unique ids and are not
# on the record, so they are left to derive.
class _Kind(StrEnum):
    """The three swebench-specific Producer kinds, pinned to the committed record's names."""

    LOCALIZER = "localizer"
    SELECTOR = "selector"
    OUTCOME = "outcome"


class _Trig(StrEnum):
    """The four swebench-specific Trigger ids, pinned to the committed record's ids. Trigger ids
    are a record contract (`substrate.RunStarted` topology descriptor and
    `substrate.TriggerFired.trigger_id`), so a derived `seeder-on-edit-locations` would move the
    id; pinning keeps the conversion to `fingerprint.qualname` only."""

    SEED = "seed"
    SELECTOR = "selector"
    OUTCOME_OK = "outcome-ok"
    OUTCOME_FAIL = "outcome-fail"


# The views the pre/post phases read. Decoded to tuples of raw payload dicts, matching the builder's
# `ctx.views[name].value()` access exactly (`[-1]["targets"]`, `int(a["round"])`, `len(...)`). View
# names are not on the record; they are pinned to the builder's names for legibility.
_EDIT_LOCATIONS: View[tuple[dict[str, Any], ...]] = View(
    ViewName(_VIEW_EDIT_LOCATIONS), lambda: KindBuffer("EditLocations"), lambda raw: tuple(raw)
)
_APPLIED: View[tuple[dict[str, Any], ...]] = View(
    ViewName(_VIEW_APPLIED), lambda: KindBuffer("AppliedPatch"), lambda raw: tuple(raw)
)
_SOLVED: View[tuple[dict[str, Any], ...]] = View(
    ViewName(_VIEW_SOLVED), lambda: KindBuffer("Solved"), lambda raw: tuple(raw)
)
# the Fragment registers the `verdicts` View; this handle only READS it (the drafted count), so it
# is not added to the Topology's views — one `verdicts` View, the Fragment's.
_VERDICTS: View[tuple[dict[str, Any], ...]] = View(
    ViewName(_VIEW_VERDICTS), lambda: KindBuffer("Verdict"), lambda raw: tuple(raw)
)


def _round_applied_decl(c: Ctx[Any], rnd: int) -> list[dict[str, Any]]:
    """The AppliedPatches of a given round, read from the `applied` View."""
    return [a for a in c[_APPLIED] if int(a["round"]) == rnd]


def _outcome_input_decl(c: Ctx[Any], *, is_selected: bool, slot: int) -> dict[str, Any]:
    """The OUTCOME producer's input. The dict's key order is a record contract: the record hashes
    it onto `substrate.TriggerFired.input_sha256`."""
    el = c[_EDIT_LOCATIONS]
    return {
        "is_selected": is_selected,
        "slot": slot,
        "localized": len(el[-1]["targets"]) if el else 0,
        "drafted": len(c[_VERDICTS]),
        "applied": len(c[_APPLIED]),
    }


def _build_edit_context(base_checkout: str, targets: tuple[str, ...]) -> str:
    """Inline the localized files' current content so the drafter edits against real bytes (the
    read_declared_files_for_diff idea). v1: targets are file paths (`file` or `file::elem` / `file:line`).

    2026-08-09 context-window guard. Pre-fix, `_build_edit_context` inlined every localized file's
    FULL source and returned. On astropy where suspect files can be ~150 KB each (io/fits/header,
    coordinates/sky_coordinate) the prompt hit 1.4 MB (~350k tokens) and every drafter call to
    the cloud tags 400'd with `{"error":"The prompt is too long: 1446140, model maximum context
    length: 262144"}` — even kimi's 262k context can't hold it. Elements ordered by AST position
    (extract_elements walks the AST top-to-bottom) plus deduplication of the target file set
    keeps the payload bounded.
    _PER_FILE_CAP + _TOTAL_CAP together bound edit_context. A file whose source exceeds
    _PER_FILE_CAP truncates at the cap boundary with a `# ... [truncated at N of M bytes]`
    marker so the drafter can see it was cut. If the running total would exceed _TOTAL_CAP,
    late files are dropped entirely and a `# ... [omitted N later files: reserving budget]`
    marker records the drop. Cap = 15 KB per file × 4 files worth of headroom = 60 KB text ≈
    15k tokens — fits every model in the ensemble (kimi 262k, glm 128k, nemotron 128k) with
    room for the issue text and the SEARCH/REPLACE preamble.

    A truncated file's SEARCH/REPLACE window is smaller but nonzero; the alternative (whole
    file → prompt-too-long → drafter dies → no patch) is strictly worse. Element-level slicing
    per SuspectElements is the honest v2 — this cap ships now to unblock the run."""
    _PER_FILE_CAP = 15_000  # bytes per file
    _TOTAL_CAP = 60_000  # bytes across all files (concatenated content, excludes headers)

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
    """The SIMPLE select: emit the patch that APPLIED. The judge's Solved event already names the first
    slot whose candidate applied cleanly; pick that AppliedPatch and emit it as the SelectedPatch. No
    test-running, no regression, no reproduction — the model emits edits, the validator applies them and
    produces the git diff, and we submit it. (The brittle test-picker SELECT is intentionally removed.)"""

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
    """The ALWAYS-EMIT terminal summary (technique #51): on SelectedPatch -> RepairSummary(SELECTED); on
    Exhausted -> RepairSummary classified by whether localization happened (NO_LOCALIZATION vs the model's
    edits not applying). Chained AFTER SelectedPatch (not on Solved) so the patch is on the log before this
    triggers termination — no race that could cancel the selector. The enum decision lives here, at the
    speaker's mouth (#2)."""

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
    """The SIMPLE coding topology: LOCALIZE -> best-of-N REPAIR -> emit the first patch that applied. A real
    substrate topology (drafters/validator/judge are producers) that emits a `SelectedPatch` (a git diff),
    with NONE of the test-running SELECT apparatus. `responders[0]` localizes; `responders` (per slot) draft
    SEARCH/REPLACE edits; the validator clones `base_checkout` per candidate, applies, and emits the diff.
    ALWAYS emits a terminal `RepairSummary` (the enumerated outcome + stage counts) and terminates on it.

    Sprint 187 (roadmap v2 S2 dual-mode): `responders=None` defaults to
    `[DeterministicResponder(seed=i) for i in range(n)]` for CI. Matches the dual-mode pattern
    every other bundled topology uses per `docs/adding-a-topology.md` § "Make it dual-mode"
    (code_review, pair_coding, recursive_decomposition). A test / demo / bundled invocation
    that supplies base_checkout + issue + repo_skeleton + known_files but no responders gets a
    byte-stable deterministic run; every existing caller passing an explicit responders list
    behaves identically.

    Sprint 149 — `firewall_instance`, when passed, runs `firewall_check` at build. `swebench_solver_arm`
    (swebench_suite.py) already goes through `prepare_swebench_case` which firewalls; `swebench_repair_arm`
    (swebench_matrix.py) firewalls at its build. The optional kwarg here is the belt-and-braces
    guard for any future caller that stitches a topology by hand: pass the raw instance and the topology
    refuses to build on a leak. Not required (existing callers pass nothing and are firewall-guarded
    upstream); when present, must pass. `Any` because the shape is the swebench instance dict."""
    if responders is None:
        from ...models import DeterministicResponder

        responders = [DeterministicResponder(seed=i) for i in range(n)]
    if firewall_instance is not None:
        from .firewall import FirewallViolation, firewall_check

        ok, reason = firewall_check(firewall_instance)
        if not ok:
            raise FirewallViolation(str(firewall_instance.get("instance_id", "?")), reason)

    # LOCALIZE (pre-loop): one model call -> SuspectFiles + EditLocations; the run-start Initial.
    localizer: Producer[Any, Any] = Producer(
        localizer_factory(responders[0], issue, repo_skeleton, known_files, top_k=top_k)(),
        (SuspectFiles, EditLocations, ModelUsage),
        name=_Kind.LOCALIZER,
        deterministic=False,
    )

    # REPAIR (the shared best-of-N + correction loop as a Fragment). The drafter and
    # validator BODIES are the swebench factories' inner generators ('s slot-ordering gate
    # lives in `repair_validate_factory` — unchanged — so the regenerated record stays reproducible).
    # `seed_on` is NOT the Fragment's concern: the Fragment leaves the seeder free, and swebench adds
    # the seed Trigger on EditLocations below (vs the run-start Initial a loop-only topology would
    # use). `draft_input_extra` merges `edit_context`, built from the localizer's EditLocations View,
    # into each draft input — the same merge the old builder fed `best_of_n_correction`, so the
    # drafter's input (hashed onto the record) is byte-identical.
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
    seeder = frag.producers[
        0
    ]  # Fragment builds the seeder first; swebench triggers it on LOCALIZE.

    # SELECT (simple) + OUTCOME (always-emit summary, #51): post-loop phases.
    selector: Producer[Any, Any] = Producer(
        _first_patch_selector_factory()(),
        (SelectedPatch,),
        name=_Kind.SELECTOR,
        deterministic=True,  # pure — picks first applied patch from input, no I/O
    )
    outcome: Producer[Any, Any] = Producer(
        _outcome_factory()(),
        (RepairSummary,),
        name=_Kind.OUTCOME,
        deterministic=True,  # pure — reads state, emits typed summary, no I/O
    )

    # LOCALIZE -> seed the loop: the seeder fires on the localizer's EditLocations (not as an Initial).
    seed_trigger: Trigger[EditLocations, Any] = Trigger(
        on=EditLocations, start=seeder, input=lambda c: None, policy=PerEvent(), name=_Trig.SEED
    )
    # SELECT: on the loop's Solved, emit the AppliedPatch at the solved slot (first applyable patch).
    selector_trigger: Trigger[Solved, Any] = Trigger(
        on=Solved,
        start=selector,
        input=lambda c: {"slot": c.event.slot, "applied": _round_applied_decl(c, c.event.round)},
        policy=PerEvent(),
        name=_Trig.SELECTOR,
    )
    # OUTCOME: on SelectedPatch -> SELECTED (chained AFTER the patch lands, so termination can't race
    # the selector); on Exhausted -> the failure classification.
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
