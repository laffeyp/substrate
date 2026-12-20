---
id: 1086
status: pending
phase: 5
pass_kind: docs
---

# Sprint 1086 — the guides name the packages and their parts

## scope

The guides under `docs/` that still describe the models, the tools, the command line and the benchmark by folders, functions and packages that are gone describe them as they are.

## prerequisites

- 1081 (the old folders are gone)
- 185 (leaves the two pages of `docs/architecture/`)
- 014, 061, 178 (change the Python block of `tool-loop-agent.md`)
- 1148, 278, 279, 280, 290 (the functions the page about SWE-bench calls)
- 602 of substrate-ui (the catalog of applications is in `backend/applications/`)
- 951 of substrate-ui (the place of the test `docs/compaction.md` names)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The packages that leave"
- the seven documents below
- `research/assay/suite.py`, `research/assay/run.py`, `research/swebench/suite.py`, `arms.py` and `matrix.py`
- `src/substrate_tools/suite.py`

## signal contract

### Emits

- none; documents only

### Consumes

- the files under `context_files`

### Invariants

- No document whose name holds a date, and no round, draft, roadmap or proposal, is changed: they are history. `docs/specs/` changes in pass 6.

## artifact contract

### Files created

- none

### Files modified

- `docs/architecture/topology-and-runtime.md`
- `docs/architecture/public-api-migration.md`
- `docs/tool-loop/tool-loop-agent.md`
- `docs/swebench/attaching-a-topology-to-swebench.md`
- `docs/design/string-literal-discipline.md`, three lines
- `docs/compaction.md`, two lines, and `docs/schema-evolution.md`, one

### Edits

Each old text stands once in its file, as the earlier cards leave it.

1. **`docs/architecture/topology-and-runtime.md`**, under "What surrounds the core". Old:

```
`models/` and `tools/` provide adapters. `cli/` exposes run/replay/inspection commands. `research/`
remains research work outside the installed core. Tests and documentation are separate consumers of
these APIs.
```

New:

```
Five packages stand beside the core in `src/` and are installed with it. `substrate_language_models`
calls models, and `substrate_tools` holds the tools a model may call and the runner that calls them.
`substrate_testing` holds helpers for tests and the conformance suite, `substrate_command_line` the
command `substrate`, and `substrate_assays` the format of an assay's results. They import the core,
and the core imports none of them. `research/` is research work and is not installed.
```

2. **`docs/architecture/public-api-migration.md`**, in the table. Old:

```
| `agents` model responders | `models/` |
| `agents/tools` | `tools/` |
| Reusable tool-loop/code-review/coding-flow compositions | `topologies/` |
```

New:

```
| `agents` model responders; `substrate.models` | `substrate_language_models` |
| `agents/tools`; `substrate.tools` | `substrate_tools` |
| `substrate.cli` | `substrate_command_line` |
| `substrate.testing_support` and `substrate.conformance` | `substrate_testing` and `substrate_testing.conformance`; the calculator is `substrate_tools.calculator` |
| `substrate.evaluation.assay_format` | `substrate_assays.assay_format` |
| `substrate.installation.home` | `substrate_home` from `substrate` |
| `substrate.topologies`: best of N, the code review, the coding flow, the tool loop | `example_topologies`, where `BestOfN`, `CodeReview`, `CodingFlow` and `ToolLoop` are classes in place of the four functions |
| `tool_runner` of the tool loop | `ToolRunner` from `substrate_tools` |
```

3. **`docs/tool-loop/tool-loop-agent.md`**.

In the second paragraph at the top. Old: ``command-line model via `CliResponder` (Claude live).`` — new: ``command-line model via `CommandLineResponder` (Claude live).``

Old:

```
terminal-first `substrate-ui` (`chat` to talk, `/exit` to leave, a model picker) and by any
```

stays. Old:

```
edge-case discovery. A per-conversation workspace root and an opt-in per-tool approval gate remain
named-but-unbuilt — see §5.*
```

New:

```
edge-case discovery. An opt-in per-tool approval gate remains named but unbuilt; see §6.*
```

In section 1. Old:

```
You hand it: a **task** (plain English), a **tool suite** (the real `FULL_SUITE` — read/write/edit/
grep/glob/bash/web_fetch, or your own), and a **model** (any local Ollama model). You get back: a run
```

New:

```
You hand it: a **task** (plain English), a **tool suite** (`file_and_shell_suite`, whose tools read,
write, edit, search, fetch and run commands, or your own), and a **model** (any local Ollama model). You get back: a run
```

In section 2. Old:

```
**The model seam** is a `Responder` (`substrate.adapters` — `OllamaResponder` for a real local LLM,
`DeterministicResponder` for the CI stand-in).
```

New:

```
**The model seam** is a `Responder` (`substrate_language_models` — `OllamaResponder` for a real local
LLM, `DeterministicResponder` for the CI stand-in).
```

In the same section, at the end of the entry that begins `- **`tool` Producer**`, one sentence is added after "the model reads it and can correct.": `What a running tool reports, such as the lines of a command, is on the record as a `ToolProgress` before the result.`

In section 5. Old:

```
`FULL_SUITE` is **autonomous by design**: `edit_file`, `write_file`, and `bash` act on the filesystem
```

New:

```
The file and shell suite is **autonomous by design**: `edit_file`, `write_file`, and `bash` act on the filesystem
```

Old:

```
- **Per-conversation workspace root (built).** `full_suite(root)` roots the tools at a working
  directory: relative paths and `bash` resolve inside it, absolute paths still go where you name them
```

New:

```
- **Per-conversation workspace root (built).** `file_and_shell_suite(root, ...)` roots the tools at a
  working directory: relative paths and `bash` resolve inside it, absolute paths still go where you name them
```

Old:

```
  launched. In the terminal, `cwd <path>` sets it (unset = the server's launch dir, the Claude-Code
  posture); the server accepts `?workspace=` and echoes it back so the terminal shows it; the runbook
  uses `--workdir`. `FULL_SUITE` (root=`.`) preserves the old cwd-relative behavior for existing callers.
```

New:

```
  launched. A session of Substrate UI has its workspace as the root, and `scripts/run_tool_agent.py`
  takes `--workdir`.
```

In section 6. Old: ``- **`CliResponder`** — any command-line model drives the tools`` — new: ``- **`CommandLineResponder`** — any command-line model drives the tools``.

In section 7. Old:

```
The **container is only a test arena**: a disposable place to let a model go *wild* with the real
`FULL_SUITE` and catch crashes and edge cases we'd never think to script — the way the
```

New:

```
The **container is only a test arena**: a disposable place to let a model go *wild* with the real
file and shell tools and catch crashes and edge cases we'd never think to script — the way the
```

The last line of the file. Old:

```
`topologies/tool_loop/{__init__,tools}.py`, `adapters/models.py`, `scripts/run_tool_agent.py`.*
```

New:

```
`example_topologies/tool_loop/`, `src/substrate_tools/`, `src/substrate_language_models/`,
`scripts/run_tool_agent.py`.*
```

4. **`docs/swebench/attaching-a-topology-to-swebench.md`**. The research code is run from a checkout, and its modules are under `research/`. From `## The attachment point` to the line before `## What the topology must do`. New:

````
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
````

Under "What the topology must do". Old: ``  `substrate.assay.swebench_matrix._wrap_ollama` for the pattern that wraps a responder in`` — new: ``  `research.swebench.matrix.wrap_ollama` for the pattern that wraps a responder in``.

Under "Reading results". Old: ``projects off this log with `substrate.api.read_record(root)`.`` — new: ``projects off this log with `substrate.read_record(root)`.``

Under "Existing built-in arms". Old:

```
Reference implementations under `substrate.assay.swebench_matrix` +
`substrate.assay.swebench_suite`:
```

New:

```
Reference implementations in `research.swebench.matrix` and `research.swebench.arms`:
```

Old:

```
- `swebench_solver_arm(name, role, *, models, n, max_rounds)` — repair arm, pre-Sprint-199c
  API kept for source-compat.
```

New:

```
- `swebench_solver_arm(name, role, *, models, n, max_rounds)` — the repair arm, with its role by
  place.
```

5. **`docs/design/string-literal-discipline.md`**, lines 139, 217 and 271. Old: ``substrate-ui `launch/catalog.py::SlotKind` `` — new: ``substrate-ui `backend/applications/catalog.py::SlotKind` ``. Old: ``- substrate-ui `launch/catalog.py:_parse_slot_spec` (slot kinds).`` — new: ``- substrate-ui `backend/applications/catalog.py:_parse_slot_spec` (slot kinds).`` Old: ``` `src/substrate/topologies/session/vocabulary.py` — the reference for session-topology kind names + PromptSource. ``` — new: ``` substrate-ui `topologies/session/session_vocabulary/kinds.py` and `prompt_sources.py` — the reference for session-topology kind names + PromptSource. ```

6. **`docs/compaction.md`**. Old:

```
- **Sizing.** Each turn's size is estimated from its rendered text (characters ÷ 4). The window keeps the newest turns whose estimate fits, oldest dropped first. (Before sprint K261 the window assumed every turn cost 800 tokens whatever its size, and dropped history a short conversation never needed to drop.)
```

New:

```
- **Sizing.** Each turn's size is counted from its rendered text with `count_tokens` of `substrate_language_models.token_count`. The window keeps the newest turns whose count fits, oldest dropped first.
```

Old: ``` `tests/test_realmodel_session_compaction.py` runs ``` — new: ``` `tests/topologies/session/prompt_assembly/test_session_compaction_real_model.py` of Substrate UI runs ```.

7. **`docs/schema-evolution.md`**, lines 3–4. Old:

```
A topology's event kinds are frozen msgspec `Struct`s declared with a
`schema_version`: `producer_kind(..., schemas=[MyEvent], schema_version=1)`. The
```

New:

```
A topology's event kinds are frozen msgspec `Struct`s declared with a
`schema_version`: `Producer(body, (MyEvent,), schema_version=1)`. The
```

### Content assertions

- `sh -c '! grep -nE "characters ÷ 4|test_realmodel_session_compaction|producer_kind\(" docs/compaction.md docs/schema-evolution.md'`
- `sh -c '! grep -nE "substrate\.(assay|adapters|api|models|tools|topologies)\b|CliResponder|FULL_SUITE|full_suite|adapters/models" docs/tool-loop/tool-loop-agent.md docs/swebench/attaching-a-topology-to-swebench.md docs/architecture/topology-and-runtime.md'`
- `sh -c '! grep -n "launch/catalog" docs/design/string-literal-discipline.md'`
- No guide names a folder of the core that is gone:

```
sh -c '! git grep -nP "src/substrate/(cli|models|tools|topologies|conformance|evaluation|testing_support|installation|examples)\b" -- README.md "docs/*.md" example_topologies ":(exclude)docs/specs" ":(exclude)docs/proof" ":(exclude)docs/cradle-x-substrate" ":(exclude)docs/architecture/public-api-migration.md"'
```

- Every import the page about SWE-bench shows resolves, but for the dataset's, which is an extra:

```
uv run --locked --extra dev --python 3.12 python -c '
import ast, importlib, re
from pathlib import Path
text = Path("docs/swebench/attaching-a-topology-to-swebench.md").read_text()
(block,) = re.findall(r"^```python\n(.*?)^```", text, re.M | re.S)
shown = [node for node in ast.walk(ast.parse(block)) if isinstance(node, ast.ImportFrom) and node.module != "datasets"]
assert len(shown) == 5
for node in shown:
    for alias in node.names:
        assert hasattr(importlib.import_module(node.module), alias.name), alias.name
'
```

- The names the two pages give exist:

```
uv run --locked --extra dev --python 3.12 python -c '
from example_topologies.best_of_n import BestOfN
from example_topologies.code_review import CodeReview
from example_topologies.coding_flow import CodingFlow
from example_topologies.tool_loop import ToolLoop, ToolProgress
from research.swebench.arms import swebench_solve_and_grade_arm, swebench_solver_arm
from research.swebench.matrix import container_arm, container_solve_and_grade_arm, host_arm, swebench_repair_arm, wrap_ollama
from substrate_language_models.command_line.responder import CommandLineResponder
from substrate_tools import ToolRunner
from substrate_tools.suite import file_and_shell_suite
import substrate_assays.assay_format, substrate_testing.conformance, substrate_tools.calculator
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/test_guides_import.py tests/test_public_api.py` returns 0

## observation contract

None; the card changes documents. Their imports are run above.

## rules

- 12: the table of `public-api-migration.md` is the one place that gives old names beside new ones.

## done criteria

A reader of the guides finds each package, function and command they name.

## notes

The page about SWE-bench imported `substrate.assay`, gone since the research code left the library, and showed a topology as a function that takes a builder, a form pass 3 replaced.

Not changed, as history: the two papers of `docs/cradle-x-substrate/`, `docs/benchmarking/`, the rounds and drafts of `docs/design/`, the roadmaps and notes of `docs/swebench/`, `tool-loop-tool-suite.md`, `tool-suite-audit-round1.md` and `docs/user-guides/`. Each says its date or its round at its top. `string-literal-discipline.md` is a draft of 2026-09-02; its three lines change because they point into the other repository as it is.

The module paths in the first column of `public-api-migration.md` are the old ones on purpose.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One statement, corrected wherever it is made, one concept.
