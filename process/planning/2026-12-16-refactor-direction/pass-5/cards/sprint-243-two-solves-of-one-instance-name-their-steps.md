---
id: 243
status: pending
phase: 5
pass_kind: functional
---

# Sprint 243 — two solves of one instance name their steps

## scope

`solve_instance.py` and `flask_solve.py` each clone, solve, read the record and grade in one `main`, with imports and a class inside it. Each step becomes a function, and both clone with `host_clone`.

## prerequisites

- 014, 163, 164 (change the imports below them), 239 (the helpers)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/scripts/solve_instance.py`, `research/scripts/flask_solve.py`, as card 014 leaves them
- `research/scripts/utils.py`, as card 239 makes it
- `research/swebench/workspace.py`, `host_clone`
- `research/swebench/solver/assemble.py`, `research/swebench/predictions.py`, `research/swebench/harness.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `solve_instance.py` takes the instance and the model by place, with the same defaults, and exits 2 for an instance the firewall refuses and 0 otherwise. Its run id and report folder are the same.
- `flask_solve.py` exits 2 when the fix does not survive the applier and 3 when no patch is selected.
- Each prints the same lines. `diff_to_search_replace` does not change.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/solve_instance.py`
- `research/scripts/flask_solve.py`

### Edits

1. **`research/scripts/solve_instance.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Solves one SWE-bench instance with a real Ollama model and grades the chosen patch in Docker.

Usage:
    uv run python research/scripts/solve_instance.py [instance_id] [model]

The defaults are pallets__flask-4045 and qwen2.5-coder:7b.
Needs the `swebench` extra, git, Docker and an Ollama server.

Environment:
    OLLAMA_BASE_URL  the Ollama server (default http://localhost:11434)
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from datasets import load_dataset

from research.scripts.utils import LITE, Instance, find_instance
from research.swebench.harness import run_swebench
from research.swebench.predictions import make_prediction, read_resolved
from research.swebench.solver.assemble import swebench_repair_topology
from research.swebench.solver.firewall import firewall_check
from research.swebench.solver.localize import full_recall_at_k, recall_at_k
from research.swebench.workspace import host_clone
from substrate import read_record
from substrate_language_models.ollama.responder import OllamaResponder

N = 2
MAX_ROUNDS = 2
MODEL_NAME = "substrate-solver"


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("instance_id", nargs="?", default="pallets__flask-4045")
    parser.add_argument("model", nargs="?", default="qwen2.5-coder:7b")
    arguments = parser.parse_args()

    instance = find_instance(load_dataset(LITE, split="test"), arguments.instance_id)
    is_screened, reason = firewall_check(instance)
    print(f"firewall_check: {is_screened} — {reason}", flush=True)
    if not is_screened:
        sys.exit(2)

    gold_files = _added_files(instance["patch"])
    events = _solve(instance, arguments.model, gold_files)
    selected = _print_findings(events, gold_files)
    if selected is None:
        print(
            "\n=== no SelectedPatch — nothing to grade "
            "(exploratory run, expected for a weak model) ===",
            flush=True,
        )
        return
    _grade(arguments.instance_id, arguments.model, selected["model_patch"])


def _added_files(diff: str) -> set[str]:
    return {
        line[6:]
        for line in diff.splitlines()
        if line.startswith("+++ b/") and line[6:] != "dev/null"
    }


def _solve(instance: Instance, model: str, gold_files: set[str]) -> list[dict[str, Any]]:
    url, base_commit = f"https://github.com/{instance['repo']}", instance["base_commit"]
    print(f"cloning {url} @ {base_commit[:10]} ...", flush=True)
    base = host_clone(url, base_commit)
    files = subprocess.run(
        ["git", "-C", base, "ls-files"], capture_output=True, text=True
    ).stdout.split()
    print(f"repo: {len(files)} files; gold touches {sorted(gold_files)}", flush=True)
    topology = swebench_repair_topology(
        responders=[OllamaResponder(model, max_tokens=2048, num_ctx=32768) for _ in range(N)],
        base_checkout=base,
        issue=instance["problem_statement"],
        repo_skeleton="\n".join(files),
        known_files=set(files),
        n=N,
        max_rounds=MAX_ROUNDS,
    )
    record = Path(tempfile.mkdtemp(prefix="solve-run-")) / "run"
    print(
        f"\nrunning the solver with {model} (n={N}, real model + real container; slow)...",
        flush=True,
    )
    asyncio.run(topology.run(record))
    return list(read_record(record))


def _print_findings(
    events: list[dict[str, Any]], gold_files: set[str]
) -> dict[str, Any] | None:
    suspect = next((e["payload"]["files"] for e in events if e["kind"] == "SuspectFiles"), [])
    applied = [event for event in events if event["kind"] == "AppliedPatch"]
    selected = next((e["payload"] for e in events if e["kind"] == "SelectedPatch"), None)
    print(f"\nLOCALIZE suspect files: {suspect}", flush=True)
    print(
        f"  recall@k: {recall_at_k(suspect, gold_files):.2f}  "
        f"full_recall@k: {full_recall_at_k(suspect, gold_files)}",
        flush=True,
    )
    print(f"REPAIR applied patches: {len(applied)}/{N}", flush=True)
    chosen = "NOTHING (no candidate survived)" if selected is None else f"slot {selected['slot']}"
    print(f"SELECT chose: {chosen}", flush=True)
    return selected


def _grade(instance_id: str, model: str, model_patch: str) -> None:
    print("\ngrading the chosen patch with the swebench oracle (Docker)...", flush=True)
    patch_hash = hashlib.sha1(model_patch.encode(), usedforsecurity=False).hexdigest()[:8]
    run_id = f"solve-{model.split(':')[0].replace('/', '_')}-{patch_hash}"
    reports = Path("process/runs/smokes/solves") / instance_id
    run_swebench(
        [make_prediction(instance_id, model_patch, model_name=MODEL_NAME)],
        dataset_name=LITE,
        run_id=run_id,
        instance_ids=[instance_id],
        report_dir=reports,
        max_workers=1,
    )
    is_resolved = read_resolved(reports, run_id, MODEL_NAME, instance_id)
    print(
        f"\n=== RESOLVED: {is_resolved} ===  "
        f"(real model {model}, exploratory, n={N}, run_id={run_id})",
        flush=True,
    )


if __name__ == "__main__":
    main()
```

2. **`research/scripts/flask_solve.py`**. Its imports. Old:

```python
import subprocess
import sys
import tempfile
from pathlib import Path

from datasets import load_dataset

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from research.swebench.solver.applier import apply_candidate  # noqa: E402

IID = "pallets__flask-4045"
REPO_URL = "https://github.com/pallets/flask"
```

New:

```python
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
```

`diff_to_search_replace` stays. From `def _checkout(` to the end of the file, everything is replaced. New:

```python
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
    print(f"\n=== RESOLVED: {is_resolved} ===  (the full solver produced a patch the oracle accepts)")


if __name__ == "__main__":
    main()
```

3. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/scripts/solve_instance.py research/scripts/flask_solve.py
```

### Content assertions

- `sh -c '! grep -nE "sys\.path|E402|def _checkout" research/scripts/solve_instance.py research/scripts/flask_solve.py'`
- Both load, the converter gives what it gave, and the responder answers both questions:

```
uv run --locked --extra dev --python 3.12 python -c '
import asyncio, runpy, sys, types
sys.modules["datasets"] = types.SimpleNamespace(load_dataset=None)
assert callable(runpy.run_path("research/scripts/solve_instance.py")["main"])
flask = runpy.run_path("research/scripts/flask_solve.py")
edits = flask["diff_to_search_replace"]("+++ b/a.py\n@@ -1,2 +1,2 @@\n x\n-y\n+z\n")
assert edits == "# path: a.py\n<<<<<<< SEARCH\nx\ny\n=======\nx\nz\n>>>>>>> REPLACE\n"
from substrate_language_models.model_call import ModelRequest
gold = flask["GoldResponder"](["a.py"], edits)
def asked(prompt): return asyncio.run(gold.respond(ModelRequest(prompt=prompt))).text
assert asked("List the suspect file paths") == "a.py\n" and asked("Repair it") == edits
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/scripts/solve_instance.py research/scripts/flask_solve.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts` returns 0

## observation contract

The second content assertion runs what needs no clone and no container. A whole run of either script needs both, and belongs to a person.

## rules

- 9: the imports, seven of them inside `main`, are at the top.
- 12: `host_clone` clones and checks out, as both scripts did; `topology.run` runs a Topology.
- 14: `main` names the steps of each script.
- 15: `GoldResponder` is given the files and the edits, where a class inside `main` took them from around it.

## done criteria

Neither script has an import, a class or a clone of its own inside a function.

## notes

`host_clone` also takes the remote `origin` away from the clone. Nothing asks for it afterwards: in `research/swebench/` only the two lines that remove it name it.

`solve_instance.py` ended with `sys.exit(0)` when nothing was selected, which is what returning does.

The line "known fix touches files" cuts eight characters of a path where `+++ b/` has six, so it prints `c/flask/blueprints.py`. It prints so today, and the card leaves it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
