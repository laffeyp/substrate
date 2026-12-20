# Deck: example-topologies, cards 161–186

The group is the 76 files `CHUNKS.md` lists under "example-topologies", and the files of `examples/` and `tests/examples/` that move with them, all in substrate. The cards are written against substrate `f26464b2` and quote each file as cards 001 to 137 and 381 to 394 leave it. substrate-ui was read at `c8944615`. Cards 187–220 are unused, and no row is left unwritten.

Cards 161 to 185 are committed in substrate, and 186 in substrate-ui. They run after 394, in the order of their numbers.

E5, 2026-12-20: 180 stopped twice and is superseded by independently reviewed cards 1141 and 1142, built in that order between 179 and 181. `DECK-recut-180.md` records the two one-file stages and the preserved checks. The group has 27 active cards.

## Concerns

From the plan, pass 5, "The example topologies, and the tool loop" and "The form of the four"; the form, "The example topologies"; `CHUNKS.md`; and the lists the earlier decks leave for this group:

1. `examples/` becomes `example_topologies/`, with its tests and every setting, command, script and string that names it.
2. `best_of_n`, `code_review`, `coding_flow` and `tool_loop` come into it from `src/substrate/topologies/`, each once, and each function becomes a named class with everything the function takes.
3. `code_review/` and `coding_flow/` get a command, a CI configuration and a record. `best_of_n/` is an engine and has none.
4. The tool loop runs its tools through `ToolRunner` and yields `ToolProgress` before `ToolResult`. `tool_runner.py`, `emit_tool_progress`, `ToolCallOrigin`, `origin` and `INJECTED_EVENT_KINDS` go.
5. Rules 11 to 21 for each module, rule 21 for each test, and the ruff ignore of `topologies/` out.

## Searches

Run from the root of each repository. `git grep -E` on this machine does not know `\b`; a search written with it found nothing and was run again without it.

### S1. The folder `examples`

`git grep -nE '(^|[^A-Za-z_])examples([^A-Za-z_]|$)' -- ':(exclude)process'`. 224 lines of `examples/` and `tests/` import it. Its packages are named in strings in 24 modules of the folder and 14 tests, as arguments of `prompt_environment` and as `prog`. Outside: `pyproject.toml` (69, 77, 191, 216, 335, 349, 356, 363, 369, 376–384), `.githooks/pre-commit` (26, 61), `demo.sh`, `scripts/gen_topology_records.py`, `tests/test_structure.py`, `tests/test_installed_public_examples.py`, `tests/support/tool_loop.py`, and 16 documents. `research/` names other repositories' `examples/` in two lines of a test, and is left out. Card 161.

### S2. The four topologies

`git grep -nE 'substrate[./]topologies' -- ':(exclude)process'`. Code outside the folder and its tests:

```
examples/best_of_n_verified/    topology.py:14, verification.py:16                          163
examples/code_evolution/        ci_configuration.py:13, topology.py:27,32                   162
examples/fanout_review/         ci_configuration.py:13, command_line.py:16, topology.py:13  171
examples/tool_loop/             ci_configuration.py:16, command_line.py:13, script.py:10,11,
                                topology.py:9,10                                            178
research/assay/                 agency.py:13 (178), coding.py:14,15,20 (162)
research/scripts/               agency_assay.py:34,35                                       178
research/swebench/solver/       assemble.py:35–37, records.py:11, repair.py:15              163
research/tests/                 test_assay_coding.py:8, test_coding_problems.py:18 (162),
                                test_swebench_repair.py:15 (163)
scripts/                        eval_agent_models.py:26,27, run_tool_agent.py:35,36 (178),
                                gen_topology_records.py:69 (171)
tests/                          tests/examples/, 14 lines; test_installed_public_examples.py:41,86
```

### S3. What substrate-ui imports

`git grep -nE '(from|import) (examples|substrate\.topologies)|"examples\.' -- '*.py' '*.sh' '*.ts'`, without `_deprecated/`, `runs/`, `process/` and the fixtures, and after cards 381 to 393:

| Path | Names | Where |
| --- | --- | --- |
| `examples.best_of_n_verified` | `BestOfNVerified`, `verify_by_model` | `launch/builders.py`, `scripts/run_best_of_n_verified.py`, `test_shipped_manifests.py` |
| `examples.fanout_review` | `FanoutReview`, `ReviewSubject` | `launch/builders.py`, `scripts/run_fanout_review.py`, `test_shipped_manifests.py` |
| `examples.fanout_review.command_line` | `DEFAULT_COMMIT`, `changed_files` | `launch/builders.py`, `scripts/run_fanout_review.py` |
| `examples.research_sweep`, `.command_line` | `Document`, `ResearchSweep`; `read_document` | `launch/builders.py`, `scripts/run_research_sweep.py`, `test_shipped_manifests.py` |
| `examples.prompts` | `prompt_environment`, with the old names of two packages | `launch/builders.py`, two scripts |
| `substrate.topologies.code_review` | `DEFAULT_ROLES` | `launch/builders.py`, `scripts/run_fanout_review.py`, `substrate_boundary.py`, two tests |
| `substrate.topologies.tool_loop.events` | `FINAL_ANSWER`, `TOOL_CALL`, `TOOL_RESULT` | `command_line/chat_stream.py`, `test_kind_names.py` |
| `substrate.topologies.tool_loop.model_step`, `.topology` | `model_step`; `tool_loop_topology` | `substrate_boundary.py`, for `demo_topologies.py` |

### S4. The codes

`ruff check --isolated` with the codes of the standard, over the four, `examples/`, their tests and `tests/support/`: 47 findings. In the source 15, all `ANN401`: `best_of_n/topology.py` (card 164), `coding_flow/topology.py` (166), `code_review/topology.py` (172), `tool_loop/topology.py` and `tool_runner.py` (176), `tool_loop/model_step.py` (179). `examples/` and `tests/examples/` have none. In the tests 32: cards 165, 170, 180 to 182 and 184.

### Found by reading

| Where, at `f26464b2` | What | Card |
| --- | --- | --- |
| `best_of_n/topology.py:56`, `coding_flow/topology.py:77` | the judge's rule, written twice | 164, 166 |
| the bodies of all four | each key of an input read from a dict with a default no Trigger leaves out | 164, 166, 172, 176, 179 |
| `coding_flow/gate.py:100` | `run_gate`, one function of 55 lines | 167 |
| `code_review/ci_configuration.py`, `examples/fanout_review/ci_configuration.py` | the same stand-ins | 171, 174 |
| `examples/tool_loop/topology.py` | a second class around the function | 178 |
| `tool_loop/model_step.py:91` | one function of 60 lines, which builds a `ToolCall` in four places | 179 |
| `tests/support/recorded_events.py`, `examples/recorded_events.py` | the same function | 183 |
| `test_parse_tool_call.py`, and five tests beside it | tests of the tools in the loop's folder | 181 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 161 | the-examples-are-the-example-topologies | move | the folder, its tests, every file that names it, `pyproject.toml`; the form's tree | 012, 014, 061, 112, 113, 123 |
| 162 | the-coding-flow-is-an-example-topology | move | the folder, its tests, its importers; two trees | 161 |
| 163 | the-best-of-n-engine-is-an-example-topology | move | the same | 162 |
| 164 | the-best-of-n-engine-is-a-class | finish | `best_of_n/topology.py`, its face; a rename by command | 163 |
| 165 | the-rounds-of-best-of-n-are-tested-in-one-file | fold | three test files into one | 164 |
| 166 | the-coding-flow-is-a-class | finish | `coding_flow/topology.py`, its face; a rename by command | 162, 164 |
| 167 | the-gate-names-its-steps | finish | `coding_flow/gate.py` | 065, 066, 162 |
| 168 | the-coding-flow-has-a-configuration-and-a-record | add | `ci_configuration.py`, `topology.py`; a record | 166, 167 |
| 169 | the-coding-flow-runs-as-a-command | add | `command_line.py`, `__main__.py`, its test | 168 |
| 170 | the-gate-and-the-flow-are-tested-apart | finish | the tests of one folder | 166–169 |
| 171 | the-code-review-is-an-example-topology | move | the folder, its tests, its importers; two trees; the old path | 112, 113, 163, 166 |
| 172 | the-code-review-is-a-class | finish | `code_review/topology.py`, its face; a rename by command | 171 |
| 173 | the-code-review-runs-as-a-command | add | `command_line.py`, `__main__.py`, its test | 172 |
| 174 | the-fan-out-review-takes-the-parts-of-the-code-review | finish | `fanout_review/command_line.py`, `ci_configuration.py` | 173 |
| 175 | a-review-is-tested-by-what-it-records | finish | the tests of one folder | 172, 173 |
| 176 | the-tool-loop-runs-its-tools-through-the-runner | fold | `tool_loop/topology.py`, `tool_runner.py`; two records | 073, 074, 161, 388 |
| 177 | a-tool-call-has-no-origin | finish | `tool_loop/events.py`, its face; two records | 176, 392, 393 |
| 178 | there-is-one-tool-loop | move | the folder, its tests, its importers, `pyproject.toml`, `Dockerfile.arena`; a tree; the old path | 111, 171, 176, 177 |
| 179 | a-step-of-the-model-reads-its-results-by-type | finish | `model_step.py`, `script.py` | 070, 178 |
| 180 | a-step-of-the-model-is-tested-by-what-it-asks | superseded | replaced by 1141 and 1142 | not built |
| 1141 | a-step-of-the-model-is-tested-by-what-it-asks | finish/move | `test_model_step_wrap_up.py` to `test_model_step.py` | 076, 179 |
| 1142 | remove-the-model-step-tests-from-the-old-file | remove | `test_tool_loop.py` | 1141 |
| 181 | what-a-tool-does-by-itself-is-tested-with-the-tools | move | tests of the tools | 070, 076, 084, 178, 1142 |
| 182 | the-tool-loop-is-tested-in-two-files | fold | the tests of one folder; an import and two calls in `research/tests/assay/test_assay_oracle.py` | 013, 1142, 181 |
| 183 | the-tests-read-a-record-as-the-examples-do | remove | `tests/support/recorded_events.py`; an import by command | 165, 169, 170, 173, 175, 1141, 182 |
| 184 | the-shared-helpers-of-the-tests-say-what-they-take | finish | three helpers, and two calls | 014 |
| 185 | the-guides-say-where-the-topologies-are | docstring | eleven documents | 161, 164, 166, 169, 171–173, 178 |
| 186 | the-apps-baselines-follow-the-example-topologies | finish | two baselines of substrate-ui | 137, 161–185 |

`pyproject.toml` is changed by 161 to 164, 166, 171, 172, 174, 178 and 179, and the form's trees by 161 to 163, 168, 169, 171, 173 and 178, each in that order.

## What each class takes, and what each event holds

Each card that makes a class says this in its invariants, and asserts the signature.

| Class | Parameters |
| --- | --- |
| `BestOfN` | `n`, `max_rounds`, `draft_body`, `validate_body`, `judge_body`, `validator_emits`, `judge_emits`, `deterministic`, `draft_input_extra` |
| `CodingFlow` | `task`, `responders`, `n`, `max_rounds`, `timeout`, `environment`, `deterministic` |
| `CodeReview` | `code`, `responders`, `judge`, `roles`, `quorum`, `deterministic`, `slow_roles`, `linger_seconds` |
| `ToolLoop` | `model_step`, `tools`, `max_steps`, `deterministic` |

No event loses a field but `ToolCall` and `ToolResult`, which lose `origin`, as the plan says. No flag and no record of any example topology goes.

Every default is the function's. For `deterministic` it is `False` in `BestOfN` and `CodingFlow`, and `True` in `CodeReview` and `ToolLoop`. Each class takes every value its function takes and does the same with it. A `max_steps` below 1 gives one tool call and the last answer; only the command refuses it, with the message it has today.

What differs, and cannot be avoided:

| Where | What differs | Why |
| --- | --- | --- |
| `ToolLoop`, against the example's class of that name | that class took its step by place, held the calculator, had `deterministic=False` as its default, and raised a `ValueError` for a `max_steps` below 1 | two forms become one, and it is the function's (178) |
| `step_input`, `answer_text`, `stopped_answer`, `trailing_failures`, and a `Script` of a caller's own | a result is a `ToolResult` and no dict, `step_input` gives a `StepInput` and no tuple, and a result without one of its four required fields is refused | rule 16 (179) |
| the bodies of `BestOfN`, `CodingFlow` and the `tool` Producer | an input without one of its keys is refused, where it had a default | rule 16; the Triggers give every key, and the bodies are private (164, 166, 176) |
| `RECORD` and `ci_configuration` of the code review | `RECORDS` and `ci_mode_topology` | the names every example topology has (171) |
| `best_of_n_fragment` and the four functions | gone, but for `tool_loop_topology` at its old path | the plan |

## Coverage of the 76 files

| Files | Card after the move |
| --- | --- |
| `best_of_n_verified/`, six files | `topology.py` calls the class by the command of 164; `__main__.py`, its docstring in 161; the other four only their imports. Read; they break no rule |
| `code_evolution/`, seven files | their imports, in 161 and 162. Read; they break no rule |
| `fanout_review/`, five files | `command_line.py`, `ci_configuration.py` in 174; `topology.py` by the command of 172; the other two only the move |
| `examples/tool_loop/`, six files | 178, and `script.py` in 179; `__main__.py` only the move |
| `topologies/__init__.py` | 162, 163, 171, 178 |
| `topologies/best_of_n/`, three files | 163, 164 |
| `topologies/code_review/`, three files | 171, 172 |
| `topologies/coding_flow/`, four files | 162, 166, 167; `task.py` only the move |
| `topologies/tool_loop/`, four files | 176 to 179 |
| `tests/support/`, fifteen files | `best_of_n_parts.py` 165; `tool_loop.py` 178, 182; `recorded_events.py` 183; `typed_ensemble.py`, `model_call_stubs.py`, `pause_resume.py` 184; the other nine were read and need no change |
| `tests/topologies/best_of_n/`, three files | 164, 165 |
| `tests/topologies/code_review/`, six files | 171, 175 |
| `tests/topologies/coding_flow/`, five files | 166, 170 |
| `tests/topologies/tool_loop/`, eight files | 176, 180 to 182 |

Tests that go, each under C12 and named in its card with where its assertions are: `test_the_old_name_gives_the_same_loop` (164); the five of `test_tool_runner_write_guard.py` and `test_session_imports_still_resolve` (176); the two that compared the code review with its committed record, which `test_committed_records.py` does for every example topology (175).

## Records

- **Written again by design (C9):** `tool_loop/records/ci_mode.record` and `scripted.record`, twice. In 176 the `tool` Producer declares `ToolProgress` and has a new body; in 177 `origin` goes.
- **New:** `coding_flow/records/ci_mode.record` (168).
- **Moved without a change:** `code_review/records/ci_mode.record` (171), and every record of `examples/` (161).

## What must stay importable until `app-imports`, and how

No example topology has a second version. Every path below is a re-export, but for the two functions.

- `examples/`: `__init__.py`, `py.typed`, `best_of_n_verified/__init__.py`, `fanout_review/__init__.py` and `command_line.py`, `research_sweep/__init__.py` and `command_line.py`, and `prompts.py`, whose `prompt_environment` is a function: it turns the old name of a package into the new one, because the old packages hold no `templates/`.
- `src/substrate/topologies/`: `__init__.py`, `code_review/__init__.py` (`DEFAULT_ROLES`), and `tool_loop/` with `__init__.py`, `events.py`, `model_step.py` and `topology.py`, whose `tool_loop_topology` is a function that returns `ToolLoop`.

The app's install script compares the source's `examples/` with the installed one, which still holds. The packing scripts are not run in between.

## What `closing` removes

Once `app-imports` has moved substrate-ui:

- `examples/`, and `"examples"` in the wheel's `packages`, in the sdist list (`"/examples"`) and in mypy's `files`
- `src/substrate/topologies/`
- in `pyproject.toml`, `"substrate.topologies"` from the `forbidden_modules` of three contracts; the two lines `substrate.topologies.** -> example_topologies.**`; and `substrate.topologies.** -> substrate_tools.*`
- in the form's tree the line `topologies/`, and in `tests/test_structure.py` the same name of `OUTSIDE_LIBRARY`

## Cross-package

Files outside the group that a card changes: `research/` and `scripts/`, by the renames of 162 to 164, 166 and 178, and `scripts/gen_topology_records.py` by hand (161, 171); `research/tests/assay/test_assay_oracle.py` by hand (182); `tests/test_structure.py` (161); `tests/test_installed_public_examples.py` (161, 171); `tests/test_guides_import.py` (178); `tests/topology/test_typed_topology.py`, two calls (184); `tests/substrate_tools/`, three files (181); the hook, `demo.sh` and the documents (161, 185); `Dockerfile.arena` (178); two baselines of substrate-ui (186).

For the groups that follow:

- **`app-imports`** rewrites every path of S3, the two package names given to `prompt_environment`, and these, which name the folder `examples`: `scripts/fetch-python-runtime.sh` 64, 71, 174, 178, 232 and 254; `scripts/install-local-substrate.sh` 86, 87, 166 and 179; `scripts/release.sh` 50; `electron/main/build_commits.ts` 58; `tests/test_runtime_packaging.py` 131 and 153; `tests/test_sync_kernel.py` 93; `launch/README.md`; `WORKING_AGREEMENT.md` 263. The extra of the distribution is still called `examples`.
- **`app-imports`**: `demo_topologies.py` calls `ToolLoop(model_step=…, tools=…, deterministic=False, max_steps=4)`, and `model_step` comes from `example_topologies.tool_loop.model_step`. Its records gain the Producer of each `ToolProgress` and lose `origin`.
- **`research-assay`**, **`research-swebench`** find `CodingFlow`, `BestOfN` and `ToolLoop` called in their files. `repair.py` and `assemble.py` still read their inputs from a dict with defaults; `convert(given, Draft)` does it here.
- **`research-assay`**: 182 removes `tests/support/tool_loop.py` with its `scripted_loop`, so 223 and 237 quote `test_assay_oracle.py` as "The test of the oracles, as card 182 leaves it" gives it, and 237 names no `tests/support/tool_loop.py`.
- **`substrate-tests-and-scripts`** finds `gen_topology_records.py` with one source by hand, `swebench_repair`, and one import inside a function. `tests/golden/` holds `name_map.json` alone.
- **`closing`** brings up to date `README.md:134`, line 33 of the runbook, and in `process/WORKING_AGREEMENT.md` rows 81, 83–86, 164–183 and 255. `docs/specs/` names `examples/` and changes in pass 6.

### The test of the oracles, as card 182 leaves it

`research/tests/assay/test_assay_oracle.py`, whole. Cards 013 and 182 are the only ones before 223 that change it.

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the log-projection and external-grader oracles and the Result they return."""

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from example_topologies.tool_loop import ToolLoop, scripted_step
from research.assay.oracle import (
    EXTERNAL_GRADER,
    LOG_PROJECTION,
    ExternalGraderOracle,
    LogProjectionOracle,
    Result,
)
from substrate_assays.assay_format import Verdict
from substrate_tools.calculator import CALCULATOR


def _final_answer_text(envelopes):
    finals = [e for e in envelopes if e["kind"] == "FinalAnswer"]
    return finals[-1]["payload"]["text"] if finals else None


async def test_log_projection_oracle_grades_off_the_record(tmp_path):
    await Runtime(tmp_path / "run").run(ToolLoop(model_step=scripted_step(), tools=CALCULATOR))
    record = list(read_record(tmp_path / "run"))
    oracle = LogProjectionOracle(extract=_final_answer_text, metric="exact_match")

    good = oracle.grade(record, "20")
    assert good.passed is True and good.score == 1.0 and good.metric == "exact_match"
    assert good.oracle_class == LOG_PROJECTION and good.replayable is True

    bad = oracle.grade(record, "21")
    assert bad.passed is False and bad.score == 0.0 and bad.replayable is True


async def test_log_projection_oracle_is_a_pure_function_of_the_record(tmp_path):
    await Runtime(tmp_path / "run").run(ToolLoop(model_step=scripted_step(), tools=CALCULATOR))
    record = list(read_record(tmp_path / "run"))
    oracle = LogProjectionOracle(extract=_final_answer_text)
    assert oracle.grade(record, "20") == oracle.grade(record, "20")


def test_external_grader_oracle_is_labeled_run_and_observe():
    calls = {"n": 0}

    def grader(envelopes, ground_truth):
        calls["n"] += 1
        return (ground_truth == "resolve", "ran the external harness")

    oracle = ExternalGraderOracle(grader=grader, metric="resolved")
    res = oracle.grade([{"kind": "X", "payload": {}}], "resolve")
    assert res.passed is True and res.score == 1.0 and res.metric == "resolved"
    assert res.oracle_class == EXTERNAL_GRADER and res.replayable is False
    assert res.detail == "ran the external harness"
    assert calls["n"] == 1

    miss = oracle.grade([{"kind": "X", "payload": {}}], "other")
    assert miss.passed is False and miss.replayable is False


def test_log_projection_oracle_supports_a_custom_compare():
    oracle = LogProjectionOracle(
        extract=lambda envs: "the answer is 20",
        metric="contains",
        compare=lambda observed, target: target in observed,
    )
    assert oracle.grade([], "20").passed is True
    assert oracle.grade([], "99").passed is False


def test_result_is_a_frozen_verdict():
    r = Result(
        verdict=Verdict.PASS, score=1.0, metric="m", oracle_class=LOG_PROJECTION, replayable=True
    )
    assert r.passed is True
    try:
        setattr(r, "verdict", Verdict.FAIL)
        raised = False
    except (AttributeError, TypeError):
        raised = True
    assert raised
```

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| In what order the four move | `coding_flow`, `best_of_n`, `code_review`, `tool_loop`: no moved one is imported by one still in `substrate` | checklist B3: the code works after every card |
| How a function's callers move to its class | in the card that writes the class, by one command, because every caller gives its arguments by name | direction 25; the pattern of 014 |
| The public names beside the class of the engine | `decide_round`, `JudgedRound` and `Body`, which `coding_flow/` uses | rules 2 and 12 |
| The names of the Producers' bodies | kept, because a record holds them | C9: no record is written again without a reason |
| The flags of the two new commands | those the other example topologies have for the same things | rule 17; the form, "the example's own flags" |
| What the record of `coding_flow/` shows | one draft that passes: three gates side by side end in an order that changes | the pattern of `code_evolution/` |
| The quorum of the command `code_review` | lowered to the number of reviewers | `FanoutReview` does so |
| The names of private steps and of tests | chosen by the cards | a name inside a part is left to the writer |

## To report

- **The app's hook between 161 and 186** fails on its gate for names, as it does between 014 and 137.
- **`example_topologies` reads `substrate.utils.describe_error` and `substrate.event`**, which are not in `substrate.__all__`. They did before, as part of the library.

## How it was read, and the probes

The 76 files, the standard, the plan, the checklist, `FORM-substrate.md`, `CHUNKS.md` and the four decks were read whole with Read. Read whole with `cat`: the directions and `FORM-substrate-ui.md`, part of the kit, the modules several example topologies share, the shared tests of `tests/examples/`, `pyproject.toml`, the structure test, the hook, the records' scripts, and every file outside the group that a card changes by hand, but for parts of the documents. Of the earlier cards, read whole: 006, 010 to 014, 020, 061, 064, 073 to 076, 111 to 113, 118, 121, 123 and 137, which are all that name a file of this group among those they change. Of the others only the rows in their decks, and the signatures in 065, 066, 070 and 084. The other example topologies and their tests move without being read: no card changes them but by command.

Probes, all in the scratch folder `example-topologies/`. Scripts lifted the cards' code blocks there and changed no card. Where a package does not exist yet, a shim gave today's modules its name.

- The final modules of the four: ruff finds nothing, and mypy takes the 22 files in strict mode.
- The tests of cards 164 to 166, 169, 170, 173, 175 and 180 to 182, and the tool loop's command test: they pass on those modules, with real gates, files and commands. The one with live models was not run.
- Old and new side by side: the tool loop with `max_steps` of -1, 0, 1, 2 and 4 records the same events, calls, results and answers; `ci_responders` gives the same stand-ins for `n` of -1, 0, 1 and 3; `run_gate` gives the same result for nine pairs of files and gate. With these, 140 tests passed.
- `best_of_n_verified` and the code review, run on the new classes, give their committed records event for event. The tool loop's two differ from theirs in the first event, in `origin`, and in the inputs that held it. The coding flow's new record is the same on two runs.
- The edits of `pyproject.toml` and of the form were followed from card 006 to 179 on copies of those two files. This showed a contract line that card 166 left without a match and an import in card 176 that the layers contract would refuse; both are mended. Five texts of contracts the script could not follow were checked by reading.
- Every old block quoted from a file that an earlier command rewrites was looked up in that file as the commands leave it.

After the review, 161, 171, 178, 180 and 182 were corrected by hand. The command of 171 for the tests was run with `perl -pe`, which prints and writes nothing back: the three files format, and ruff finds no unused or missing name. The two `find` commands of 178 were tried on a small repository made for it. The test of the oracles, as 182 leaves it, passes on the final modules of the loop, five tests.

No card was applied to any copy of the tree. The moves, `lint-imports`, the structure test, the wheel, the Docker image and card 186 have not been run.
