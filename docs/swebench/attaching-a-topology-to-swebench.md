# Attaching a topology to the SWE-bench runner

Substrate's SWE-bench runner grades a topology against real SWE-bench instances through the
official swebench harness (Docker per grade, official `run_swebench` subprocess). The runner
does the git clones, image pulls, firewall checks, salvage-resume, per-repo per-cell timeouts,
error classification, and cells-JSONL writing. The topology does the solve.

## The attachment point

`research.assay.suite.Arm` is the attachment. An `Arm` packages a topology under a name; the
runner fires the Arm on each prepared Case and grades the resulting record. `research/` is not
installed with the package, so this runs from the root of a checkout, with the extra `swebench`
(`uv sync --extra swebench`) and Docker.

```python
import asyncio
import json

from datasets import load_dataset

from research.assay.run import run_suite_with_salvage
from research.assay.suite import Arm
from research.swebench.solver.records import SelectedPatch
from research.swebench.suite import prepare_swebench_case, swebench_suite
from substrate import Initial, Producer, Topology


# 1. The topology. Whatever Producers, Triggers, Views and TerminationPolicy it declares, it must
#    emit a SelectedPatch before it ends, because that is what the SWE-bench oracle grades. It makes
#    its own models; the runner passes none.
class MySolver(Topology):
    def __init__(self, issue: str) -> None:
        async def solve(issue: str):
            yield SelectedPatch(slot=0, model_patch="...", reason="first draft")

        solver = Producer(solve, (SelectedPatch,))
        super().__init__(producers=(solver,), initial=(Initial(solver, issue),))


# 2. The Arm. `build` takes the prepared Case and gives the Topology. `role="full"` is the default.
arm = Arm(name="my_topology", build=lambda case: MySolver(case.payload["issue"]))

# 3. The cases, one for each instance of the dataset.
instances = list(load_dataset("princeton-nlp/SWE-bench_Lite", split="test"))[:10]
cases = [prepare_swebench_case(instance) for instance in instances]

# 4. The Suite. Without a `control_arm` the report compares nothing.
suite = swebench_suite(
    cases=cases,
    arms=[arm],
    report_root="./grade-reports",
    dataset_name="princeton-nlp/SWE-bench_Lite",
)


# 5. The sweep. `on_outcome` is called for each cell, and each cell's record lands under `root_dir`.
async def append_row(outcome):
    with open("./cells.jsonl", "a") as file:
        file.write(json.dumps({
            "arm": outcome.arm.name,
            "case_id": outcome.case.case_id,
            "verdict": outcome.result.verdict.value if outcome.result else "no_verdict",
            "elapsed_ms": outcome.elapsed_ms,
        }) + "\n")


outcomes = asyncio.run(run_suite_with_salvage(
    suite,
    root_dir="./records",
    trials=1,
    concurrency=4,
    on_outcome=append_row,
))
```


## What the topology must do

The Arm contract:

- **Its topology must emit `SelectedPatch(slot: int, model_patch: str, reason: str)`** before the
  run finalises. `SelectedPatch` is the terminal event the SWE-bench oracle reads. A topology
  that never emits `SelectedPatch` grades as fail (no patch to grade) or, if `swebench_solve_and_grade_suite`
  is used, as `verdict=no_verdict, reason=docker_error` when the essential-path producer failed.
- **Its topology owns its model choices.** The runner does not pass a `model=` argument. The
  topology's `build(case)` constructs whichever `Responder` instances the topology needs —
  one responder, multiple responders, an ensemble, whatever the topology wires. See
  `research.swebench.matrix.wrap_ollama` for the pattern that wraps a responder in
  `RateLimitedResponder` under the current Ollama tier.

## Reading results

Two shapes come out per run:

1. **Cells JSONL**: one line per (arm × case × trial), whatever your `on_outcome` callback
   writes. Substrate's built-in runner (`research/scripts/assay_swebench_confirmatory.py`) writes a
   detailed row: `verdict`, `reason`, `source`, `elapsed_ms`, `model_calls`, `prompt_tokens`,
   `completion_tokens`, `reproduction`, `recall_at_k`. Your own topology-attachment reader can
   record whatever fields it needs.
2. **Per-cell records** under `root_dir/{arm}__{case}__t{trial}/`: the full substrate event
   log for that cell — every `ModelUsage`, `Draft`, `Candidate`, `Verdict`, `SelectedPatch`,
   `GradeResult`, `substrate.ProducerStarted/Completed/Failed`. Any topology-level metric
   projects off this log with `substrate.read_record(root)`.

## When to use the built-in runner vs. rolling your own

The built-in runner `research/scripts/assay_swebench_confirmatory.py` is designed for the substrate
project's own comparative experiments: multiple pre-registered arm modes (`solver`, `pass1`,
`matrix`, `solve_and_grade`), pre-registration gate, foreign-config resume guard, model
preflight, image prepull, batch-grade opt-in. It reads a large env-var configuration surface.

A topology author test-driving their own topology should NOT edit the built-in runner. The
pattern above — six library calls, ~30 lines — is the intended attachment surface. The built-in
runner is one specific consumer of that library, not the library.

## Existing built-in arms

Reference implementations in `research.swebench.matrix` and `research.swebench.arms`:

- `swebench_repair_arm(name, *, models, n, max_rounds)` — best-of-N repair topology, no
  in-topology grading.
- `swebench_solve_and_grade_arm(name, role, *, models, report_root, dataset_name, ...)` —
  same shape plus an in-topology grade producer that emits `GradeResult`.
- `container_arm(name, role, *, model, max_steps)` — agent-loop-in-Docker topology.
- `container_solve_and_grade_arm(name, role, *, model, report_root, dataset_name, ...)` —
  container arm with in-topology grader.
- `host_arm(name, role, *, model)` — host-side backend.
- `swebench_solver_arm(name, role, *, models, n, max_rounds)` — the repair arm, with its role by
  place.

Each is a working example of the Arm contract.
