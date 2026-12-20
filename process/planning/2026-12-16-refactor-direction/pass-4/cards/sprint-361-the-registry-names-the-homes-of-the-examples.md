---
id: 361
status: pending
phase: 4
pass_kind: docs
---

# Sprint 361 — the registry names the homes of the examples

## scope

The rows of `process/WORKING_AGREEMENT.md` that name a home this pass moves give the new one: the command line, `on_failure`, the calculator, the conversation engine, every example, their records, tests and guide. The shared modules of `examples/` have a row, and Jinja2 has its entry among the external packages.

## prerequisites

- 001, 004, 006, 008, 010, 016, 018, 055, 101, 145, 221 (the shared modules, the extra and the helpers of the tests)
- 321 to 333 and 346 to 360 (the homes as the pass leaves them)

## context_files

- `../sdd-kit-3/AGENTS.md`, hard rule 7 and "What you should never do"
- `process/WORKING_AGREEMENT.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `examples/prompts.py`, as card 008 creates it

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- A row of a home that does not move does not change.

## artifact contract

### Files created

- `process/archive/WORKING_AGREEMENT-2026-12-19-before-pass-4-homes.md`, a copy of the file before this card

### Files modified

- `process/WORKING_AGREEMENT.md`

### Edits

First `cp process/WORKING_AGREEMENT.md process/archive/WORKING_AGREEMENT-2026-12-19-before-pass-4-homes.md`. Then the edits below, in `process/WORKING_AGREEMENT.md`. Line numbers are those of the file at `2a33cd0b`, which no earlier card of the pass changes. Each old block is one or more whole lines, but for that of line 81.

**`process/WORKING_AGREEMENT.md`**, line 79. Old:

```markdown
| CLI (`run`, `replay`, `inspect`, `validate`, `tail`, `conformance`, `resume`, `stats`) | `substrate/cli/` | Click + Rich; public API only. |
```

New:

```markdown
| CLI (`run`, `replay`, `inspect`, `narrate`, `validate`, `tail`, `conformance`, `resume`, `stats`, `install`) | `substrate/cli/`, one module for each command; what several of them call in `utils.py` | Click + Rich. Runs a topology from a module and reads a record; the examples have their own commands. |
```

**`process/WORKING_AGREEMENT.md`**, line 81, a part of the line. Old:

```markdown
coding_flow, the swebench_solver Repairer, the tests and code_evolution all import from `best_of_n`, never from coding_flow;
```

New:

```markdown
coding_flow, the swebench_solver Repairer and the example `best_of_n_verified` all import them from `best_of_n`, and so do the tests, never from coding_flow;
```

**`process/WORKING_AGREEMENT.md`**, line 88. Old:

```markdown
| `on_failure` (the failure path: a body's exception becomes one declared event, catching `Exception` only) | `substrate/producer/failure.py` | Writes no state (B3). `describe_error` is in `substrate/utils.py`. |
```

New:

```markdown
| `on_failure` (the failure path: a body's exception becomes one declared event, catching `Exception` only) | `substrate/producer/error_to_event.py` | Writes no state (B3). `producer/failure.py` is the old path, kept until pass 6. `describe_error` is in `substrate/utils.py`. |
```

**`process/WORKING_AGREEMENT.md`**, line 146. Old:

```markdown
| The calculator's tools: `CALCULATOR`, `Add`, `Mul`, `TOOL_NAME_ADD`, `TOOL_NAME_MUL` | `substrate/testing_support/calculator.py` | The add and mul tools a scripted session and the tests run, apart from the example's two model steps; no product module imports it; writes no state. |
```

New:

```markdown
| The calculator's tools: `CALCULATOR`, `Add`, `Mul`, `TOOL_NAME_ADD`, `TOOL_NAME_MUL` | `substrate/tools/calculator.py` | The add and mul tools that the example `examples/tool_loop/`, a scripted session and the tests run. `testing_support/calculator.py` is the old path. Writes no state. |
```

**`process/WORKING_AGREEMENT.md`**, lines 168–176, from the row of the calculator example to the row of the examples' records. Old: the nine lines whose first cells begin `The calculator example`, `The conversation engine`, `The conversation instruments`, `The calibration score`, `The conversation examples`, `The demonstration examples`, `The spec references`, `The CI configuration of each example` and `The examples' committed CI records`. New:

```markdown
| What every example calls: the shared arguments and the run (`run_flags`, `model_flags`, `run_example`), the environment of its prompts (`prompt_environment`), the Responder of a named model (`model_responder`) | `examples/command_line.py`; `examples/prompts.py`; `examples/responders.py` | What `--root` and `--model` mean, what a run prints and returns, where a template is looked for and which adapter answers a name. `command_line.py` prints; the others write no state. |
| The conversation engine (`Conversation`, `Speaker`, `Outcome`, `Turn`, `TRANSCRIPT`) | `examples/conversation/topology.py`; `examples/conversation/events.py` | Hides the order of the turns, the rounds, and what a speaker is given of the conversation and of the instruments; writes no state. |
| The conversation instruments (`CommonGroundKeeper`, `RepairDetector`, `Grader`, each a Topology to include, with their events; `ScoringRule`, `select_scoring_rule`, `losses_by_speaker`) | `examples/conversation/instruments/{common_ground,repair,grader,scoring}.py`; `ScoringError` in `exceptions.py` beside them | What each one listens to and hands to the next speaker, and the proper scoring rules; writes no state. |
| The calibration score (`python -m examples.conversation.score RECORD`) | `examples/conversation/score.py` | Hides how a record's `Grade` events become a loss for each speaker, and the exit 2 on a record without them; writes stdout and stderr. |
| The examples that configure the engine (`Debate`, `IntelAsymmetry`, `NaturalConversation`, `PrisonersDilemma`) | `topology.py` in `examples/{debate,intel_asymmetry,natural_conversation,prisoners_dilemma}/` | What the speakers are told and what is read from an answer; writes no state. `speaker_responders`, in `examples/conversation/responders.py`, gives the two sides the stand-ins or one model for both. |
| The examples that call a model in a loop (`AdversarialPair`, `PairCoding`, `RecursiveDecomposition`, `CodeEvolution`, `ToolLoop`) | `topology.py` in `examples/{adversarial_pair,pair_coding,recursive_decomposition,code_evolution,tool_loop}/`; the cost and the selection of `code_evolution` in its `cost.py` and `selection.py` | Each demonstrates one loop. `code_evolution` takes its task and its gate from `substrate/topologies/coding_flow/` and runs the gate in a throwaway folder; `tool_loop` includes the library's `tool_loop_topology`. |
| The three reference topologies of the product spec (`Ensemble`, `Pipeline`, `CodeSynthesis`) | `topology.py` in `examples/{ensemble,pipeline,code_synthesis}/`; the inner run of code synthesis, `CheckedWriting`, in its `writing.py` | The spec's R-1, R-2 and R-3; `code_synthesis` writes the record of its inner run. |
| The examples that Substrate UI also has in an old form (`BestOfNVerified`, `FanoutReview`, `ResearchSweep`) | `topology.py` in `examples/{best_of_n_verified,fanout_review,research_sweep}/`; the two ways to verify in `best_of_n_verified/verification.py` | Git and the documents are read in their `command_line.py`. The old modules, `manifests/` and `templates/` stay in `substrate/examples/` until pass 5. |
| The examples without a model (`GameOfLife`, `WordCount`, `KMeans`) | `topology.py` in `examples/{game_of_life,word_count,k_means}/`; the rule of life in `game_of_life/grid.py`, Lloyd's algorithm in `k_means/lloyd.py` | Writes no state. |
| The CI configuration of each example (`RUNS`, `RECORDS`) | `examples/<name>/ci_configuration.py` | Hides which deterministic stand-ins an example runs with, whether it pauses and is resumed, and how many records it has. |
| The examples' committed CI records | `examples/<name>/records/`; `ci_mode.record` in each, with `bare.record` in `natural_conversation`, `glider.record` in `game_of_life` and `ci_mode_inner.record` in `code_synthesis` | Written by `scripts/gen_topology_records.py` only, which also rewrites the `code_review` and `swebench_repair` records beside their code; `scripts/diff_regenerated_records.py` regenerates each into a temporary folder and fails on any divergence from its committed form (E1). |
```

**`process/WORKING_AGREEMENT.md`**, lines 178–180. Old: the three lines whose first cells begin `The examples' tests`, `The examples' README` and `The contract that nothing in the package imports`. New:

```markdown
| The examples' tests, and the helpers the tests of every example read | `tests/examples/<name>/`; `tests/examples/test_committed_records.py` and `test_examples_as_commands.py` over all of them; `tests/support/recorded_events.py` (`recorded`), `ollama_models.py` (`require_models`), `echoing_model.py` (`Echoes`) and `model_call_stubs.py` (`Says`, `Raises`, `Remembers`) | A fresh run of each CI configuration is compared with its committed records, and each example is started with `python -m`. Each example that calls a model has a `test_real_model.py`. Writes no state beyond `tmp_path`. |
| The examples' guide (the commands, the layout, what each example shows) | `examples/README.md` | Writes no state (E1). |
| The contracts that nothing in the package imports `examples` or `research`, that no example imports the command line, and that no example imports another but the conversation engine | `pyproject.toml`, the `forbidden` contracts "public package does not import the examples, private UI or research" and "examples do not import CLI", and the `independence` contract "an example imports no other example but the conversation engine" | Run by `uv run lint-imports` in the pre-commit hook and the CI job. |
```

**`process/WORKING_AGREEMENT.md`**, under "External SDK bridge mappings", before its last entry. Old:

```markdown
### python-ulid, click, rich
```

New:

```markdown
### jinja2 — VERIFIED against **3.1.6** (2026-12-19, pass 4)
- **Used for:** the prompts of the examples, in `examples/prompts.py` alone. It is in the optional extra `examples` and in `dev`; the library does not import it.
- **Verified surface:** `Environment(loader=..., undefined=StrictUndefined, autoescape=select_autoescape(), trim_blocks=True, lstrip_blocks=True)`; `PackageLoader(package)` reads the package's `templates/` and raises `ValueError` when there is none; `ChoiceLoader([...])` asks each loader in turn; `Environment.get_template(name).render(**values) -> str` raises `UndefinedError` for a value the template names and the caller leaves out. The last newline of a file is dropped, and a `.j2` file is not escaped. *Status: VERIFIED.*

### python-ulid, click, rich
```

### Content assertions

- `sh -c 'git show HEAD:process/WORKING_AGREEMENT.md | cmp - process/archive/WORKING_AGREEMENT-2026-12-19-before-pass-4-homes.md'`, run before the commit
- `sh -c '! sed -n "/^## Canonical home registry$/,/^## Canonical home registry — daily driver/p" process/WORKING_AGREEMENT.md | grep -nE "ci_configurations|spec_references|_bare|game_of_life_glider|substrate/examples/(conversation|debate|tool_loop)"'`
- `sh -c 'for p in examples/command_line.py examples/prompts.py examples/responders.py examples/conversation/topology.py examples/conversation/responders.py examples/conversation/score.py examples/code_evolution/cost.py examples/code_evolution/selection.py examples/code_synthesis/writing.py examples/best_of_n_verified/verification.py examples/game_of_life/grid.py examples/k_means/lloyd.py src/substrate/producer/error_to_event.py src/substrate/tools/calculator.py tests/support/echoing_model.py; do n="${p#src/}"; grep -qF "$(basename "$n")" process/WORKING_AGREEMENT.md && test -f "$p" || exit 1; done'`
- `uv run --locked --extra dev --python 3.12 python -c "from examples.conversation.instruments import CommonGroundKeeper, Grader, RepairDetector, ScoringError, ScoringRule, losses_by_speaker, select_scoring_rule"`

### Command exit codes

- `git diff --check -- process/WORKING_AGREEMENT.md` returns 0

## observation contract

None; documentation.

## rules

- 16: each home is stated once, in the registry, and is the one the form gives.

## done criteria

Every home of an example in the registry exists.

## notes

The kit's hard rule 7 asks for the registry, and its list of what an agent never does asks that a new dependency be recorded.

Line 81 said that `code_evolution` imports the records of `best_of_n`. It never did: its old and its new form take the task and the gate from `coding_flow`.

The calculator's row was out of date before this pass: `testing_support/calculator.py` has been a re-export of `tools/calculator.py` since an earlier one. It is mended here because the example imports the new place.

The old row of the contract quoted a name, "nothing in the package imports examples or research", that `pyproject.toml` does not have.

Card 265 of pass 3 archived the file in the same way.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file and its archived copy, one concept.
