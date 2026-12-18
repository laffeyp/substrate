# Deck: close, cards 441–473

33 cards that close pass 1, written on branch `pass1-run2` at `ae037a7f`; 470–473 were added at `58b240e1`. They start from the tree as cards 001–435 leave it. No card here was run.

## Build order

Number order. Cards 441–447, 449–451 and 453–456 depend on no other closing card. The rest wait for the cards named. Card 469 is the last that changes substrate. Cards 470–473 change `../substrate-ui` only and are committed there, on a branch `pass1-run2` cut from its HEAD. Nothing is committed in substrate-ui between card 011 and card 470.

| Card | What it does | Depends on |
| --- | --- | --- |
| 441 | `tests/runtime/`: 24 files, four imports | 001–435 |
| 442 | `tests/producer/`: 3 files | 001–435 |
| 443 | `tests/event/`: 2 files | 001–435 |
| 444 | `tests/route/`: 1 file | 001–435 |
| 445 | `tests/topology/`: 5 files | 001–435 |
| 446 | `tests/record/`: 4 files | 001–435 |
| 447 | `tests/record/projections/`: 2 files | 001–435 |
| 448 | `tests/`: 3 files, one path | 441–446 |
| 449 | `tests/cli/`: 5 files | 001–435 |
| 450 | `tests/models/`: 10 files | 001–435 |
| 451 | `tests/models/command_line/`: 7 files | 001–435 |
| 452 | `tests/models/ollama/`: 7 files | 450, 451 |
| 453 | `tests/tools/`: 14 files, four paths | 001–435 |
| 454 | `tests/topologies/tool_loop/`: 8 files | 001–435 |
| 455 | `tests/topologies/best_of_n/`: 3 files | 001–435 |
| 456 | `tests/topologies/code_review/`: 4 files | 001–435 |
| 457 | `tests/topologies/coding_flow/`: 5 files | 450–456 |
| 458 | `pyproject.toml`: the import contracts name the final tree | 039, 078, 001–435 |
| 459 | `cli/_common.py` removed | 101–107, 120, 121, 252, 353, 449 |
| 460 | `_support/` removed | 458, 459 |
| 461 | `docs/api.md` | 028, 036, 037, 460 |
| 462 | `docs/architecture/`, two documents | 460 |
| 463 | `.githooks/pre-commit` runs the structure test | 460 |
| 464 | the runbook's round 6 | 460, 463 |
| 465 | the home registry: library rows | 460 |
| 466 | the home registry: the other packages | 465 |
| 467 | the home registry: tests and language measures | 441–457, 466 |
| 468 | the lint codes of rules 1 to 21 move into `pyproject.toml`; `ruff-form.toml` removed | 001–460 |
| 469 | `OPEN_REASON` and the mark that reads it go | 001–468 |
| 470 | substrate-ui: `scripts/baselines/names.json` and `private_imports.json` | 469 |
| 471 | substrate-ui: `.importlinter` | 470 |
| 472 | substrate-ui: the runbook's round 13 | 464, 470 |
| 473 | substrate-ui: one test docstring | 452, 470 |

458 comes before 460 because import-linter stops with "does not exist" on a contract that names a missing module, and the commit hook runs it.

## Test files

`git ls-files tests` outside `fixtures/` and `golden/`, against the form's "Tests (rule 10)". Every tracked test file has a place; none is left out. 107 files move, each in one card. The others stay: `tests/record/` (19 of its 22 files), `tests/conformance/`, `tests/examples/`, `tests/scripts/`, `tests/support/`, `tests/topology/test_builder_equivalence.py`, and the four files at the top of `tests/`.

pytest collects 1,279 tests from `tests` at `ae037a7f`. The moved ones, by card:

| Card | 441 | 442 | 443 | 444 | 445 | 446 | 447 | 448 | 449 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tests | 144 | 24 | 8 | 2 | 24 | 27 | 40 | 13 | 41 |

| Card | 450 | 451 | 452 | 453 | 454 | 455 | 456 | 457 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tests | 47 | 30 | 51 | 275 | 40 | 6 | 9 | 22 |

Each card checks its number on the old paths before the move and on the new ones after.

### What the moves break

| Where | Change | Card |
| --- | --- | --- |
| `test_robustness_failures.py`, `test_robustness_ingestion.py`, `test_robustness_storage_and_cooldown.py` | `tests.kernel.robustness_topologies` to `tests.runtime.robustness_topologies` | 441 |
| `tests/record/test_damage_inside_a_record.py` | `tests.kernel.test_append_at_rest` to `tests.runtime.test_append_at_rest` | 441 |
| `test_guides_import.py` | `parents[2]` to `parents[1]` | 448 |
| `test_bash_arguments.py`, `test_edit_and_write_arguments.py`, `test_fetch_and_calculator_arguments.py`, `test_read_tool_arguments.py` | `parents[2]` to `parents[1]` | 453 |

Every other moved file that finds a path from `__file__` keeps its depth: `test_failure_frames.py`, `test_resume.py`, `test_typed_topology.py`, `test_vocabulary_parity.py`, `test_failure_surfacing.py`, `test_code_review_declared.py`, `test_tool_loop_declared.py`. Before these cards run, the `tests-record` cards rename `tests/record/support.py` to `record_topologies.py` and `tests/support/tool_bytes.py` to `tool_schemas.py`, and delete `tests/support/manifest_field.py`; none of the three moves here. `scripts/gen_fixture_records.py` imports `tests.record.record_topologies`, which stays. `pyproject.toml`, `ruff-form.toml`, `.github/`, `.githooks/` and the scripts name no folder that moves. No fixture or golden file names a test path.

## substrate-ui

Searched at `ca6087b5`: every tracked file, JSON and YAML included, outside `process/`, `runs/`, `_deprecated/`, `BLACKBOARD.md` and `KIT_DIARY.md`, for `_support`, `cli._common`, `bus.py`, `event.py`, `route.py`, substrate's old test folders, its runbook, and every `../substrate` path. What pass 1 breaks:

| File | What it names | Card |
| --- | --- | --- |
| `scripts/baselines/names.json` | 50 paths that move or go | 470 |
| `scripts/baselines/private_imports.json` | 3 paths that move; two private imports the form adds, one it ends | 470 |
| `.importlinter` | `substrate._support` (twice), `substrate.cli._common` | 471 |
| `RUNBOOK-2026-12-16-project-r12.md`, line 63 | substrate's round 5 | 472 |
| `tests/orchestration/drivers/test_context_tokens_lookup_real_model.py`, line 5 | `tests/agents/models/test_ollama_context_tokens.py` | 473 |

Both baselines change in one commit, the first on the branch, because the hook runs both checks on every commit. Counted with the scripts' own functions: the names baseline holds 2,796 and the files have 2,007, so `--update` raises nothing once the two files of `entries/` are applied to the committed counts, as the checks do: `harness/shakeout/fanout_and_polls_scene.ts` is held only there. `research/scripts/assay_repair_topology_verify.py` leaves the names baseline, because card 386 deletes it. The private-import baseline is exact at 56 in 35 files, and the finished tree has 54 in 35. Its two rises are `_EventCapExceededError` in `runtime/producer_supervisor.py` (cards 038, 073) and `_ServerError` in `models/ollama/connection.py` (card 192).

`substrate.assay` in `.importlinter` was gone before this pass; card 471 takes it out with the other two.

## Searches

At `ae037a7f`, outside `process/` and `CHANGELOG.md`:

- `git grep -nE "tests[./](kernel|record|agents|command_line|library|topology|conformance|examples|scripts|support)|from tests|import tests"`.
- `git grep -nE "__file__|parents\[|\.parent" -- tests conftest.py scripts research`.
- The file name of every moved test, as a word, over the whole repository.
- `git grep` for `_support`, `cli/_common`, `bus.py`, `event.py` and `route.py` in every tracked file that is not Python or a record. The hits are the lines cards 458, 461, 462, 464 and 468 change.
- Each file that imports `_support` or `_common`, against the cards that change it: every one has a finishing card.
- `ruff check --config ruff-form.toml .`: 141 findings, before and after the codes of rules 11 to 21 joined the file. All are of rules 6, 8 and 9 (`D100` 65, `PLC0415` 41, `D104` 22, `N818` 10, `D400` 2) and one `INP001`. Each is in a file that an earlier card changes or a closing card removes.
- `git ls-files` for zero-byte files: `py.typed` and the two `per-turn.md` files that card 161 removes.
- substrate-ui: no tracked Python, shell or TOML file imports `substrate._support` or `substrate.cli._common`.

`git grep -E` on this machine does not read `\b`: a pattern that holds it finds nothing. The searches above spell out the word's end.

Checked in memory, with nothing written: each old block of cards 458 and 461–469 occurs in its file as many times as the card says, `pyproject.toml` still parses after 039, 458 and 468, and its per-file ignores are then the ones it has now, less `examples/tests/**`, and those of `ruff-form.toml`, no others.

### The finished tree

On 2026-12-18, with every other group's cards final, the edits of cards 001–435 were followed in memory in build order, then the moves and code of 441–469. Nothing was written to either repository, and no test was run; the text was kept in two temporary files outside them, since deleted. Every edit of 001–435 found its old text. On the result:

- `src/substrate/` holds exactly the form's target tree, and every module meets the rules `tests/test_structure.py` checks.
- `ruff check --config ruff-form.toml` and `ruff format --check`, file by file, find nothing but `INP001` on files that are not on disk yet, which a file-by-file run cannot judge.
- No test function or parametrize mark changes from today, so the collected counts in cards 441–457 stand.
- Every name that substrate-ui imports from substrate resolves (1,093 import names), and so does every absolute import of substrate inside this repository (1,971).
- Each name that a registry row of cards 465–467 gives a home is defined there; the other names a row mentions are types with a row of their own, or words.

## Settled

- **`substrate.record.utils`** joins layer 5 and the sources of "core implementations remain closed" (card 458). The form's "Layers" leaves it out; the supervisor confirmed the place.
- **The commit hook.** The plan's gate and `standards/python-form.md` ask for the structure test in the commit hook and CI. The hook runs no pytest today. Card 463 adds it while the failures are still expected; card 469 makes it strict.
- **`OPEN_REASON`** goes with the `pytestmark` line: with an empty reason both are dead code.
- **The runbook** says a stale runbook is fixed by a new round, not an edit. Card 464 writes round 6 and puts round 5 in `process/archive/`, beside round 4.
- **`CONTRIBUTING.md`, line 53,** says `docs/api.md` is generated by `scripts/gen_api_docs.py`, which does not exist. Card 464 already edits the file and corrects the line: the page is written by hand, and `tests/test_public_api.py` compares it with `substrate.__all__`.
- **Rules 11 to 21.** Card 468 moves every code and ignore `ruff-form.toml` holds. Six codes are on already through ruff's defaults, `BLE` and `S`, and are not listed twice; the card checks that they are on. `ANN401`, `SLF001` and `FBT001` stay off until the passes the form names. The code the cards write was read against the same rules: the check scripts of 468 and 470 and the one-line checks of 458 and 461 were rewritten. The source and test lines of 441, 448, 453 and 469 change a path or an import, or remove code, and break no rule.
- **`examples/tests/**`** leaves the per-file ignores (card 468): no such folder exists.
- **`process/WORKING_AGREEMENT.md`** asks for the prior version in `process/archive/` before a large change. Card 465 puts it there.
- **Registry rows for the language measures** name substrate-ui, where those files are tracked (card 467).

## The form against the decks

Every item of `FORM-substrate.md` that pass 1 has to carry out has a card. The points below are not carried out, or the form is wrong against the facts.

- **`E402`.** Settled in the form on 2026-12-18. A script or test that puts a folder on `sys.path` before it imports from there keeps its `noqa`. The three in `tests/record/test_inspect.py` move to the top (card 260).
- **`producer.exceptions` and `record.exceptions`** are in the sources of "core implementations remain closed" since card 039 was corrected.
- **The plan's gate** says every `__init__.py` has an `import`. The form excepts three collections of modules, `examples/`, `examples/tool_loop/` and `testing_support/`, and the structure test follows the form.

## Stale text that pass 1 did not cause

No card changes these.

- `docs/design/substrate-as-a-tool.md`, line 96, and `docs/swebench/attaching-a-topology-to-swebench.md`, line 95, name `substrate.api`, which is gone.
- `docs/adding-a-topology.md`, line 9, names `substrate.declaration`; `docs/tool-loop/tool-loop-agent.md`, line 42, `substrate.adapters`; `docs/walkthroughs/README.md`, lines 49 to 51, `substrate.reference.walkthrough`; `docs/compaction.md`, line 18, `tests/test_realmodel_session_compaction.py`. None of them exists.
- `src/substrate/examples/README.md` names `src/substrate/agents/patterns/code_review/` and gives its commands paths under `examples/`.
- `docs/cradle-x-substrate/three-way-intersection.md` and `docs/design/string-literal-discipline.md` name modules that were gone before this pass.
- `process/WORKING_AGREEMENT.md`: line 78 says `__all__` has 84 names, and it has 117; line 248 names `language/token_count.py`; lines 262, 263 and 281 name `agents/` outside the registry; lines 340, 349 and 350, in the hand-author log, name modules that have since moved or gone; rows 195 to 198 and 206 name old substrate-ui paths.
