# Pass 4.1: what pass 4 dropped from the examples

*Done 2026-12-19, commits `d5d067ac` and `45786a8e` on `pass4`. The old code is at `6c026dc9`, in `src/substrate/examples/` and `tests/examples/`.*

Pass 4 removed features of the examples, and their tests with them, so no test failed. Every old example and every removed test was read beside the new one. These are back, each with a test:

| Example | What is back |
| --- | --- |
| `conversation/` | `converge_at` and the event `Converged`, which ends the run |
| its instruments | each asks the Responder it is given; `Instrument`, for an instrument of the caller's own; the repair status as a rule of the round (`always`, `misaligned_in_even_rounds`); the names `common-ground`, `repair` and `grader`; `Grade.claim` |
| its scoring | a rule of the caller's own (`ScoringRule` is a Protocol); `Prediction` and `Outcome`; the log loss's `epsilon`; `score_grades`; exit code 64 of the score command |
| `adversarial_pair` | `Challenge.severity`, which reaches the writer |
| `pair_coding` | code the caller gives, in chunks; the event `ChunkBoundary`; `Suggestion.suggested_text`; the code so far in the navigator's input |
| `code_synthesis` | code the caller gives, in chunks (`given_writing`); the place of the inner record (`--inner-root`) |
| `code_evolution` | the caller's cost function, time limit and environment; the default task; several models (`--model a b`); `Fitness.correct`, `Exhausted.best_cost`; a program that passes without a cost ends in `Evolved` |
| `tool_loop` | a step that follows a script of tool calls (`scripted_step`, `listed`), and the script that multiplies the first tool's result |
| `fanout_review` | `roles`, `slow_roles`, `linger_seconds`, with their flags; `ReviewSubject.chars` |
| `game_of_life` | `blinker(rows, cols)` and `glider(rows, cols)`, with `--size`; the default grid and number of generations |
| `ensemble` | the adjudicator's system prompt; a model of its own for the adjudicator (`--adjudicator-model`) |
| `pipeline` | the refused text and its row in `FailureReason`; `operator_override`; a refused event without a row is escalated and stops nothing |
| `ensemble`, `pipeline`, `code_synthesis` | the result told in words after the run (`report.py`) |
| all that had a configuration | `substrate run --topology-module examples/ci_configurations.py:<name>` |

What pass 4 added stays. The three commands of the old walkthrough exited with 64 on a wrong argument; their successors exit with 2, as every example does.

## One version of each example

Pass 4 had left old versions of `best_of_n_verified`, `fanout_review` and `research_sweep` in `src/substrate/examples/`, because the app imported them. They are deleted on `pass5` (`3bdf112c` in substrate, `d2914853` in substrate-ui). The wheel installs `examples/`, and the app uses those. The manifests, bundles and wizard templates that stood beside the old versions are in the app. The app's tests of the old versions went with them; the tests of the new ones are in `tests/examples/`.

The app's suite then gave 2,267 passed and 23 failed. All 23 were in the tests of the packing scripts, whose stand-in for substrate had no `examples/`; with it, the 51 tests of those two files pass.

## Checks

ruff, mypy, the import contracts and the structure test exit 0. `pytest tests research/tests`: 2,351 passed, 8 skipped. The 19 tests of the examples with live models passed. 20 of 20 examples match their committed records.
