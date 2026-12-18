# Deck: tests-examples-scripts

The 43 tracked Python files under `scripts/` and `tests/examples/`, read at `049546fe` on branch `pass1-run2`. 24 cards, 331–354, change 38 files; 5 files meet the form. Numbers 355–365 are unused.

## Concerns of pass 1 that reach these files

- `_support/` goes: each import of it changes to the name's home.
- `cli/_common.py` becomes `cli/utils.py`.
- An error class is imported from the errors module that defines it.
- No empty files: an `__init__.py` outside `src/substrate` that holds only a header is removed.
- Each module opens with one plain sentence, with no history and no path that does not exist. A script keeps its usage below the sentence (cards 333–339), checked against its code.

## Files

| File | Card |
| --- | --- |
| `scripts/_deprecated/docker_runner_smoke.py` | 333 |
| `scripts/_deprecated/regression_seam_smoke.py` | 333 |
| `scripts/agent_arena.py` | meets the form |
| `scripts/build_lexicon_kobak.py` | 334 |
| `scripts/build_lexicon_liwc2007.py` | 334 |
| `scripts/check_package_names.py` | 335 |
| `scripts/diff_regenerated_records.py` | meets the form |
| `scripts/eval_agent_models.py` | 336 |
| `scripts/gen_fixture_records.py` | meets the form |
| `scripts/gen_topology_records.py` | 337 |
| `scripts/gen_walkthrough_records.py` | 337 |
| `scripts/probe_provider_rate_limit.py` | 338 |
| `scripts/run_tool_agent.py` | 339 |
| `scripts/strip_comments.py` | meets the form |
| `scripts/wrap_comments.py` | meets the form |
| `tests/examples/__init__.py` | 332, removed |
| `tests/examples/code_evolution/__init__.py` | 331, removed |
| `tests/examples/code_evolution/test_code_evolution_join.py` | 340 |
| `tests/examples/code_evolution_task.py` | 340 |
| `tests/examples/conversation/__init__.py` | 331, removed |
| `tests/examples/conversation/test_conversation_declared.py` | 342 |
| `tests/examples/conversation/test_conversation_demos.py` | 342 |
| `tests/examples/conversation/test_conversation_engine.py` | 343 |
| `tests/examples/conversation/test_instruments_grader.py` | 344 |
| `tests/examples/conversation/test_instruments_scoring.py` | 344 |
| `tests/examples/conversation/test_natural_conversation_ablation.py` | 343 |
| `tests/examples/conversation/test_score_command.py` | 345 |
| `tests/examples/spec_references/__init__.py` | 332, removed |
| `tests/examples/spec_references/test_reference_topologies.py` | 346 |
| `tests/examples/test_adversarial_pair.py` | 347 |
| `tests/examples/test_code_evolution.py` | 341 |
| `tests/examples/test_code_evolution_declared.py` | 341 |
| `tests/examples/test_examples_are_declarations.py` | 350 |
| `tests/examples/test_examples_through_the_command_line.py` | 351 |
| `tests/examples/test_game_of_life.py` | 348 |
| `tests/examples/test_game_of_life_declared.py` | 348 |
| `tests/examples/test_golden_master.py` | 350 |
| `tests/examples/test_pair_coding.py` | 347 |
| `tests/examples/test_real_model_demos.py` | 352 |
| `tests/examples/test_recursive_decomposition.py` | 349 |
| `tests/examples/test_recursive_decomposition_declared.py` | 349 |
| `tests/examples/test_topology_pressure.py` | 353 |
| `tests/examples/test_topology_replay.py` | 354 |

### The five that meet the form

`ruff check --config ruff-form.toml` passes on each of the five. Each first line is one whole sentence, no docstring cites a numbered sprint, stage, card, review or decision, the repository paths they name exist, and none imports `_support`, `cli._common` or an error class. Their later paragraphs stay: rule 8 asks for a first line that is one sentence, and the form asks for a new opening only where the docstring is missing, its first line is not a whole sentence, or it holds history.

- `scripts/agent_arena.py`: "Run the tool-loop agent WILD in a disposable container, to surface crashes and edge cases." Line 85 prints the whole docstring as its `--help` text.
- `scripts/diff_regenerated_records.py`: "Prove the committed CI-mode records are what their CI configurations still write."
- `scripts/gen_fixture_records.py`: "Write the committed records of the record tests' own topologies." It imports `tests.record.support`, which stays in place until the closing cards move the test folders.
- `scripts/strip_comments.py`: "Remove every comment but the one at the top of a file, and check that the code is unchanged." It says a `NOTE:` block is "kept until a card removes it", which describes what the script does and cites no number.
- `scripts/wrap_comments.py`: "Wrap comments and docstrings at 100 columns, in place."

## Prerequisites outside the group

| Card | Needs |
| --- | --- |
| 339 | the `core` card (001–060) that defines `RunStatus` in `src/substrate/runtime/run_result.py` |
| 344 | the `examples` card (141–170) that creates `src/substrate/examples/conversation/instruments/exceptions.py` |
| 353 | the `cli-tools` card (101–140) that creates `src/substrate/cli/utils.py` |

Inside the group, 332 follows 331. Every other card stands alone.

## Searches

Run from the repository root.

- `git ls-files scripts tests/examples | grep '\.py$'`: 43 files.
- `git grep -nE '_support|cli\._common' -- scripts tests/examples`: two imports, `scripts/run_tool_agent.py:29` (`RunStatus`) and `tests/examples/test_topology_pressure.py:22` (`EXIT_OK`). The other matches are `substrate.testing_support`.
- `git grep -nwE '<the form's 30 error classes>' -- scripts tests/examples`: one import, `ScoringError` in `tests/examples/conversation/test_instruments_scoring.py:13`.
- `ast.get_docstring` of each file, printed and read against the brief's list of history words. Five files have no docstring: the four `__init__.py` and `code_evolution_task.py`.
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml scripts tests/examples`: five findings, the same five files (`D104` four times, `D100` once).
- `git ls-files 'tests/*.py' 'research/tests/*.py' | xargs -n1 basename | sort | uniq -d`: `__init__.py` and `conftest.py` only, so no two test files share a basename once the `__init__.py` files go.
- Found by reading: `test_examples_through_the_command_line.py` says its examples replay, and no test in it replays one; `gen_topology_records.py`, `gen_walkthrough_records.py`, `test_score_command.py` and `test_examples_through_the_command_line.py` name paths that do not exist.

## The tests today

- `uv run --locked --extra dev --python 3.12 pytest tests/examples tests/scripts -q`: 146 passed, 1 failed, in 600 seconds. The failure is `tests/examples/test_real_model_demos.py::test_ensemble_real_disagreement_and_cancel`, which calls live Ollama models; run alone afterwards, it passed.
- `python -m py_compile` passes on all 15 scripts.
- `python scripts/check_package_names.py` exits 0.

Card 352 therefore checks its file with `-k test_pipeline_cascade_halt_and_resume`, the one test in it that calls no model, and card 332 runs `tests/examples` with `-m "not realmodel"`.

## Coverage of scripts by tests

`tests/scripts/test_run_tool_agent.py` covers `run_tool_agent.py`, and card 339 runs it. No test covers the scripts of cards 333, 334, 336, 337 and 338, which are compiled, or of card 335, which is run.
