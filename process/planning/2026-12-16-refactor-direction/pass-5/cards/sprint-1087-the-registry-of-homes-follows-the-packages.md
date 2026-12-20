---
id: 1087
status: pending
phase: 5
pass_kind: docs
---

# Sprint 1087 — the registry of homes follows the packages

## scope

The rows of `process/WORKING_AGREEMENT.md` give each type, function and test the home it has after this pass. The edition before goes to `process/archive/`, as those before passes 1, 3 and 4 did.

## prerequisites

- 1081 (the old paths are gone)
- 1088, 1089 (the script a new row names)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/WORKING_AGREEMENT.md`, "Canonical home registry" and "External SDK bridge mappings"
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "What pass 5 changes"

## signal contract

### Emits

- none; documents only

### Consumes

- the files under `context_files`

### Invariants

- The hand-author authorization log and every other section stay as they are: they tell what was done when.
- No row goes without its names standing in another.

## artifact contract

### Files created

- `process/archive/WORKING_AGREEMENT-2026-12-20-before-pass-5-homes.md`

### Files modified

- `process/WORKING_AGREEMENT.md`

### Edits

Run from the root of the repository, in this order.

1. The edition before:

```
cp process/WORKING_AGREEMENT.md process/archive/WORKING_AGREEMENT-2026-12-20-before-pass-5-homes.md
```

2. The paths, in the two sections alone:

```
perl -pi -e '
  if (/^## Canonical home registry$/ .. /^## SWE-bench external substrates/) {
    s{\bsubstrate/(?:src/substrate/)?models/}{substrate_language_models/}g;
    s{\bsubstrate/(?:src/substrate/)?tools/}{substrate_tools/}g;
    s{\bsubstrate/(?:src/substrate/)?cli/}{substrate_command_line/}g;
    s{\bsubstrate/(?:src/substrate/)?evaluation/}{substrate_assays/}g;
    s{\bsubstrate/(?:src/substrate/)?conformance/}{substrate_testing/conformance/}g;
    s{\bsubstrate/(?:src/substrate/)?testing_support/}{substrate_testing/}g;
    s{\bsubstrate/(?:src/substrate/)?topologies/}{example_topologies/}g;
    s{\bsubstrate/installation/home\.py}{substrate/utils.py}g;
    s{\bsubstrate\.testing_support\b}{substrate_testing}g;
    s{\bsubstrate\.cli\b}{substrate_command_line}g;
    s{\btests/models/}{tests/substrate_language_models/}g;
    s{(?<!ui )\btests/tools/}{tests/substrate_tools/}g;
    s{\btests/cli/}{tests/substrate_command_line/}g;
    s{\btests/conformance/}{tests/substrate_testing/conformance/}g;
    s{\btests/(?:topologies|examples)/}{tests/example_topologies/}g;
    s{(?<![\w./])examples(?=/|\.[a-z<])}{example_topologies}g;
  }
' process/WORKING_AGREEMENT.md
```

3. The rows whose text changes too. Each is named by its beginning, as step 2 leaves it, and is replaced whole.

The row that begins ``| `Runtime` and `RunOptions` ``; in it, old: ``` `start_producer`, `cancel_producer` and `live_instances` for code that reaches a live run; ``` — new: ``` `start_producer`, which returns the instance it starts, `cancel_producer` and `live_instances` for code that reaches a live run; ```.

Under the row that begins ``| How a run opens: ``, one row is added:

```
| `append_input`, an event from outside for a record with no live run | `substrate/topology/at_rest.py`; `RecordNotAtRestError` in `substrate/record/exceptions.py` | Takes the record's lock, writes the start, the event and the end of an input Producer, restates the pause, and opens the next run of a finalised record with the `RunStarted` it had; returns the seq of the event. |
```

The row that begins ``| Shared best-of-N + correction contract: ``. New:

```
| The events of the best-of-N engine: `Draft`, `Candidate`, `Verdict`, `Solved`, `Exhausted` | `example_topologies/best_of_n/events.py` | `coding_flow/`, `best_of_n_verified/`, the SWE-bench repair and the tests import them from `example_topologies.best_of_n`. `ModelUsage` is in `substrate_language_models/model_call.py`. |
```

The row that begins ``| Shared best-of-N + correction LOOP BUILDER: ``. New:

```
| The best-of-N engine: `BestOfN`, with `decide_round`, `JudgedRound` and `Body` | `example_topologies/best_of_n/topology.py` | A Topology with no initial Producer, for another to include: the rounds of drafts, their validators and the judge, with the caller's own bodies. It is configured and not run by itself. |
```

The row that begins ``| The code-review topology ``. New:

```
| The code review (`CodeReview`, `DEFAULT_ROLES`, `CRITIQUES`, `CritiquePosted`, `VerdictRendered`), its command and its record | `example_topologies/code_review/topology.py`, with `command_line.py`, `ci_configuration.py` and `records/` beside it | A reviewer for each role, a quorum Join that starts one judge, and the rest cancelled on the verdict. `fanout_review/` configures it. |
```

The row that begins ``| The coding-flow topology ``. New:

```
| The coding flow (`CodingFlow`), its command and its record; `ci_responders` and `walkthrough_responders` | `example_topologies/coding_flow/topology.py`, with `command_line.py` and `records/`; the two functions in its `ci_configuration.py` | Best of N over programs, which includes `BestOfN` and is judged by a real gate. |
```

The row that begins ``| The report's per-arm measures ``. New:

```
| The report's per-arm measures (`ArmCells`, `ReproductionAgreement`, `repro_aggregate`) | `research/assay/arm_measures.py` | Hides how an arm's results become a pass^k cell, a repro 2x2 with kappa and per-trial booleans; writes no state (R3). |
```

In the row that begins ``| The research tests and their fixtures ``, old: ``` The per-run `SUBSTRATE_HOME` and the live event log of real-model tests stay shared, in the root `conftest.py`. ``` — new: ``` The per-run `SUBSTRATE_HOME` is set in the root `conftest.py`, and the live event log of real-model tests is the plugin `tests/support/live_events.py`, which it registers. ```.

In the row that begins ``| The building blocks' tests ``, old: ``` (with `test_python_home.py`, the release of the app's Python home by `substrate_command_line.interpreter`; building blocks B17 takes the module and its tests to substrate-ui in stage 6) ``` — new: ``` (with `test_python_home.py`, the release of the app's Python home by `substrate_command_line.interpreter`) ```.

The row that begins ``| `substrate_home` (the per-user state root: ``. New:

```
| `substrate_home` (the per-user state root: `SUBSTRATE_HOME`, else `~/.substrate`) | `substrate/utils.py`; a public name of `substrate` | Writes no state (B1, ruling 8). |
```

In the row that begins ``| The deprecated outside events: ``, old: ``` | The deprecated outside events: `ExternalEvent`, `append_at_rest`, `RecordNotAtRestError` | `substrate/runtime/external_event.py`; `RecordNotAtRestError` in `substrate/runtime/exceptions.py` | The form `input_producer` replaces. ``` — new: ``` | The deprecated outside events: `ExternalEvent`, `append_at_rest` | `substrate/runtime/external_event.py` | The form `input_producer` and `append_input` replace. ```.

In the row that begins ``| The calculator's tools: ``, old: ``` The add and mul tools that the example `example_topologies/tool_loop/`, a scripted session and the tests run. `testing_support/calculator.py` is the old path. Writes no state. ``` — new: ``` The add and mul tools that the command of `example_topologies/tool_loop/`, a scripted session and the tests run. Writes no state. ```.

The row that begins ``| The tool loop's event kinds ``. New:

```
| The tool loop's events (`ToolCall`, `ToolResult`, `FinalAnswer`, `ToolProgress`) and their kinds (`FINAL_ANSWER`, `TOOL_CALL`, `TOOL_RESULT`) | `example_topologies/tool_loop/events.py` | The fields a tool step puts on the record; a record names each kind by its Struct's class name. The session of substrate-ui declares its own, with `ToolCallOrigin`. Writes no state. |
```

In the row that begins ``| `model_step` (the body of the loop's `model` Producer) ``, old: ``` `ModelStep` is its type, and `step_input`, ``` — new: ``` `ModelStep` is its type, `StepInput` what a step is given, and `step_input`, ```.

The row that begins ``| `tool_runner`, `build_tool_context`, `emit_tool_progress` ``. New:

```
| `ToolRunner`, `ToolOutput`, `ToolOutcome` | `substrate_tools/runner.py` | One runner for each run: the refusals (unknown tool, argument error, missing argument, a second `write_file` to the file the last one landed on), the worker thread and the cancel hooks, the 48,000-byte cap and the `read_file` marker. It yields each piece a running tool reports and last the outcome, and knows no event and no topology. Writes the last write of its run. |
```

The row that begins ``| `tool_loop_topology` (the `_Vocab` names, ``. New:

```
| `ToolLoop` (the triggers, the step budget, the wrap-up, the `results` View) | `example_topologies/tool_loop/topology.py` | The tool loop as a named class; takes its model step and its tools as arguments, with no default for either, and runs the tools through `ToolRunner`. |
```

In the row that begins ``| The examples that call a model in a loop ``, old: ``` runs the gate in a throwaway folder; `tool_loop` includes the library's `tool_loop_topology`. ``` — new: ``` runs the gate in a throwaway folder; `tool_loop` is described in its own rows above. ```.

In the row that begins ``| The examples that Substrate UI also has in an old form ``, old: ``` | The examples that Substrate UI also has in an old form (``` — new: ``` | The examples that Substrate UI starts (```; and old: ``` Git and the documents are read in their `command_line.py`. The old modules, `manifests/` and `templates/` stay in `substrate/examples/` until pass 5. ``` — new: ``` Git and the documents are read in their `command_line.py`. Their manifests and bundles are in Substrate UI, in `backend/applications/manifests/`. ```.

In the row that begins ``| The examples' committed CI records ``, old: ``` which also rewrites the `code_review` and `swebench_repair` records beside their code; ``` — new: ``` which also rewrites the `swebench_repair` record beside its code; ```.

The row that begins ``| The code_review pattern's CI configuration `` goes: the row of the code review and that of every example's CI configuration hold it.

In the row that begins ``| The examples' tests, and the helpers ``, old: ``` `tests/support/recorded_events.py` (`recorded`), `ollama_models.py` ``` — new: ``` `example_topologies/recorded_events.py` (`recorded`), `tests/support/ollama_models.py` ```.

The row that begins ``| The contracts that nothing in the package imports ``. New:

```
| The contracts that hold the layers: the core imports no package above it but for `__main__.py`, the packages beside it stand in their order, no example topology imports `research`, the command line, or another example topology but the engine it configures | `pyproject.toml`, `[tool.importlinter]` | Run by `uv run lint-imports` in the commit hook and CI. `FORM-substrate.md`, "What each may import", gives the order. |
```

In the row that begins ``| The rule that nothing in the package imports a name containing ``, old: ``` Parses tracked `.py` files under `src/substrate` (`git ls-files`). ``` — new: ``` Parses tracked `.py` files under `src/` (`git ls-files`). ```.

The row that begins ``| The rule that string loads ``. New:

```
| The rule that string loads (`import_module`, `__import__`, `spec_from_file_location`) stay in the command line | `scripts/check_string_loads.sh` | A grep over `git ls-files` for the `.py` files of `src/` outside `src/substrate_command_line/`; the `importlib` package itself is allowed. Run in the commit hook and CI. |
```

Under it, one row is added:

```
| What one commit offered and another does not | `scripts/compare_offers.py`; `scripts/offer_changes.toml` | Reads both commits from git and compares the public names, the commands and options, and the parameters, Structs and fields of the example topologies, with the defaults of the options and parameters; each change stands in the list beside the line of the plan that names it. Run at the close of a pass. |
```

4. Under "External SDK bridge mappings", in the entry of `tokenizers`. Old:

```
(`language/token_count.py`, session vocabulary § AG; moved out of `topologies/session/` in sprint 507 to the `substrate.language` leaf) with the Claude tokenizer file the package ships (`language/tokenizers/claude-tokenizer.json`,
```

New:

```
(`substrate_language_models/token_count.py`, session vocabulary § AG) with the Claude tokenizer file the package ships (`substrate_language_models/tokenizers/claude-tokenizer.json`,
```

### Content assertions

- `test -s process/archive/WORKING_AGREEMENT-2026-12-20-before-pass-5-homes.md`
- No row of the two sections names an old home:

```
sh -c '! sed -n "/^## Canonical home registry$/,/^## SWE-bench external substrates/p" process/WORKING_AGREEMENT.md | grep -nE "substrate/(src/substrate/)?(models|tools|cli|evaluation|conformance|testing_support|topologies|installation|examples)/|best_of_n_topology|code_review_topology|coding_flow_topology|tool_loop_topology|emit_tool_progress|until pass 5"'
```

- Every Python file of this repository that the registry gives as a home, by its full path, is there:

```
uv run --locked --extra dev --python 3.12 python -c '
import re
from pathlib import Path
text = Path("process/WORKING_AGREEMENT.md").read_text()
registry = text.split("\n## Canonical home registry\n", 1)[1].split("\n## Canonical home registry — daily driver", 1)[0]
missing = []
for row in registry.splitlines():
    cells = row.split(" | ")
    if len(cells) < 3 or "substrate-ui" in cells[1]:
        continue
    for path in re.findall(r"`((?:substrate\w*|example_topologies|research|scripts|tests)/[\w/]+\.(?:py|sh|toml))`", cells[1]):
        if not (Path("src") / path).exists() and not Path(path).exists():
            missing.append(path)
assert not missing, missing
'
```

- The sections that tell history are the same:

```
sh -c 'A=process/archive/WORKING_AGREEMENT-2026-12-20-before-pass-5-homes.md; sed -n "/^## SWE-bench external substrates/,\$p" "$A" > "${TMPDIR:-/tmp}/agreement-before.txt"; sed -n "/^## SWE-bench external substrates/,\$p" process/WORKING_AGREEMENT.md | diff "${TMPDIR:-/tmp}/agreement-before.txt" -'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

None; the card changes a document.

## rules

- 12: one row for each thing, and the order of the layers is told once, in the form.

## done criteria

A builder who looks a type up in the registry finds the file that holds it.

## notes

The assertion over the registry may name a file that an earlier card renamed and this card does not know of. The builder reports the name (E4); the row is then corrected, not the assertion.

The table "Canonical home registry — daily driver" changes by step 2 alone. Its rows for the app's files are `writer-closing-b`'s to check against the app, and it says of each when it was set.

`License: Apache-2.0` in "Project identity" and in the scope quoted from the BLACKBOARD is older than the license of today, `PolyForm-Noncommercial-1.0.0`. It is no home of a package, and stays for the Architect.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
