# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Solves pallets__flask-4045 from its known fix through the applier and the solver pipeline.

Usage:
    uv run python research/scripts/flask_solve.py

It takes no arguments, calls no model, and needs the `swebench` extra, git and Docker. It exits 2
when the fix does not survive the applier and 3 when the pipeline selects no patch.
"""

from __future__ import annotations

import asyncio
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from datasets import load_dataset

from research.scripts.utils import LITE, Instance, find_instance
from research.swebench.harness import run_swebench
from research.swebench.predictions import make_prediction, read_resolved
from research.swebench.solver.applier import apply_candidate
from research.swebench.solver.assemble import swebench_repair_topology
from research.swebench.workspace import host_clone
from substrate import read_record
from substrate_language_models.model_call import ModelRequest, ModelResponse, ModelUsage

IID = "pallets__flask-4045"
REPO_URL = "https://github.com/pallets/flask"
MODEL_NAME = "substrate-solver"
RUN_ID = "flasksolve"


def diff_to_search_replace(diff: str) -> str:
    lines = diff.splitlines()
    out: list[str] = []
    path: str | None = None
    i, n = 0, len(lines)
    while i < n:
        ln = lines[i]
        if ln.startswith("+++ b/"):
            path = ln[6:].strip()
            i += 1
            continue
        if ln.startswith("@@"):
            i += 1
            search: list[str] = []
            replace: list[str] = []
            while i < n and not lines[i].startswith("@@") and not lines[i].startswith("diff --git"):
                h = lines[i]
                if h.startswith("+"):
                    replace.append(h[1:])
                elif h.startswith("-"):
                    search.append(h[1:])
                elif h.startswith(" "):
                    search.append(h[1:])
                    replace.append(h[1:])
                i += 1
            if path and (search or replace):
                out.append(
                    f"# path: {path}\n<<<<<<< SEARCH\n"
                    + "\n".join(search)
                    + "\n=======\n"
                    + "\n".join(replace)
                    + "\n>>>>>>> REPLACE"
                )
            continue
        i += 1
    return "\n".join(out) + "\n"


class GoldResponder:
    def __init__(self, files: list[str], edits: str) -> None:
        self._files = files
        self._edits = edits

    async def respond(self, request: ModelRequest) -> ModelResponse:
        is_asked_for_files = "suspect file" in request.prompt
        text = "\n".join(self._files) + "\n" if is_asked_for_files else self._edits
        usage = ModelUsage(
            model="gold",
            prompt_tokens=len(request.prompt.split()),
            completion_tokens=len(text.split()),
            wall_ms=0,
            estimated=True,
        )
        return ModelResponse(text=text, usage=usage)


def main() -> None:
    instance = find_instance(load_dataset(LITE, split="test"), IID)
    gold = instance["patch"]
    edits = diff_to_search_replace(gold)
    touched = [line[8:] for line in gold.splitlines() if line.startswith("+++ b/")]
    print(f"known fix touches files: {touched}")
    print(f"converted to {edits.count('<<<<<<< SEARCH')} SEARCH/REPLACE block(s)", flush=True)

    print(f"cloning {REPO_URL} @ {instance['base_commit'][:10]} ...", flush=True)
    base = host_clone(REPO_URL, instance["base_commit"])
    _refuse_a_mangled_fix(edits, base, gold)
    selected = _solve(instance, base, edits)
    if selected is None:
        print("ERROR: no SelectedPatch")
        sys.exit(3)
    _grade(selected["model_patch"])


def _refuse_a_mangled_fix(edits: str, base: str, gold: str) -> None:
    result = apply_candidate(edits, base)
    print(f"\napplied: {result.applied}")
    if not result.applied:
        print(f"ERROR: {result.error}")
        sys.exit(2)
    produced, expected = _changes(result.model_patch), _changes(gold)
    if produced != expected:
        print("ERROR: produced patch is NOT content-equivalent to the gold fix (converter mangle)")
        print("  produced:", produced[:6])
        print("  gold:    ", expected[:6])
        sys.exit(2)
    print("produced patch is content-equivalent to the gold fix (self-verified)")


def _changes(diff: str) -> list[str]:
    return sorted(
        line.rstrip()
        for line in diff.splitlines()
        if line.startswith(("+", "-")) and not line.startswith(("+++", "---"))
    )


def _solve(instance: Instance, base: str, edits: str) -> dict[str, Any] | None:
    listing = subprocess.run(["git", "-C", base, "ls-files"], capture_output=True, text=True)
    files = listing.stdout.strip().split("\n")
    gold = instance["patch"]
    gold_files = sorted({line[6:] for line in gold.splitlines() if line.startswith("+++ b/")})
    topology = swebench_repair_topology(
        responders=[GoldResponder(gold_files, edits)],
        base_checkout=base,
        issue=instance["problem_statement"][:4000],
        repo_skeleton="\n".join(files),
        known_files=set(files),
        n=1,
        max_rounds=1,
    )
    record = Path(tempfile.mkdtemp(prefix="solve-")) / "run"
    print("\nrunning the full solver pipeline...", flush=True)
    asyncio.run(topology.run(record))
    events = list(read_record(record))
    kinds = [event["kind"] for event in events]
    print(
        f"pipeline emitted: SuspectFiles={kinds.count('SuspectFiles')}, "
        f"AppliedPatch={kinds.count('AppliedPatch')}, "
        f"SelectedPatch={kinds.count('SelectedPatch')}",
        flush=True,
    )
    return next((e["payload"] for e in events if e["kind"] == "SelectedPatch"), None)


def _grade(model_patch: str) -> None:
    print("grading the SelectedPatch with the swebench oracle (Docker)...", flush=True)
    reports = Path("process/runs/smokes/flask")
    run_swebench(
        [make_prediction(IID, model_patch, model_name=MODEL_NAME)],
        dataset_name=LITE,
        run_id=RUN_ID,
        instance_ids=[IID],
        report_dir=reports,
        max_workers=1,
    )
    is_resolved = read_resolved(reports, RUN_ID, MODEL_NAME, IID)
    print(
        f"\n=== RESOLVED: {is_resolved} ===  (the full solver produced a patch the oracle accepts)"
    )


if __name__ == "__main__":
    main()
