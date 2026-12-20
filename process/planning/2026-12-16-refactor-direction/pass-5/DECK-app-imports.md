# Deck: app-imports, cards 401–420

The group is the 252 Python files `CHUNKS.md` lists under "app-imports", the packing scripts and their tests, and `electron/main/build_commits.ts`, all in substrate-ui. The cards are written against substrate-ui `c8944615`. They use substrate as the decks of cards 001 to 186 and 381 to 394 leave it, and quote each file of the app as cards 137, 186 and 381 to 394 leave it. The block is full, and no row is left unwritten.

All cards are committed in substrate-ui after 186. Under E5, 401 is superseded by independently reviewed 1143, 1144 and 1145, followed by 402–420: 22 active cards. The replacement chain begins with `bash scripts/install-local-substrate.sh`; `DECK-recut-401.md` records its checks. This line uses an immutable sibling substrate snapshot throughout.

## Concerns

From the plan, pass 5; `FORM-substrate-ui.md`, "The Python", "Layers" and "What the app bundles"; `CHUNKS.md`; and the lists the earlier decks leave for this group:

1. The imports of every package that left `substrate` go to its new name, one package to a card. A name that moved to another module goes to its home.
2. `examples` becomes `example_topologies`, in imports, in strings and in the packing scripts, which then name every import package of the wheel.
3. `demo_topologies.py` calls `ToolLoop`.
4. `substrate_boundary.py` and `session_errors.py` go.
5. The contracts of `.importlinter` follow, and each still checks something.

## Searches

Run from the root of substrate-ui at `c8944615`, each without `_deprecated/`, `runs/`, `process/` and `harness/fixtures/`. `git grep -E` on this machine does not know `\b`; each pattern that needs it runs with `-P`. The output of S1 to S3 is at the end of this deck.

- **S1. The packages that left.** `git grep -nP '^\s*(from|import) substrate\.(models|tools|evaluation|installation|cli|conformance|testing_support|topologies|examples)\b' -- '*.py'`: 367 lines. Nothing imports `substrate.conformance` or `substrate.examples`.
- **S2. The examples.** `git grep -nP '^\s*(from|import) examples\b|"examples\.' -- '*.py'`.
- **S3. The two root modules.** `git grep -nP '^\s*(from|import) (substrate_boundary|session_errors)\b' -- '*.py'`.
- **S4. The same names outside an import.** `git grep -nP '(substrate_boundary|session_errors)'` and `git grep -nP 'substrate[./](models|tools|evaluation|installation|cli|conformance|testing_support|topologies|examples)\b'`, over every kind of file:

```
.importlinter:53,74                            substrate.cli                         410
.importlinter:78                               substrate.testing_support             409
.importlinter:83,142                           substrate_boundary                    419
.jscpd.json:11,13; setup.cfg:12,14             both root modules                     416, 419
electron-builder.config.js:54,57,69,72         both, twice                           416, 419
scripts/check_complexity.py:49,51              both                                  416, 419
scripts/check_dead_code.py:67,69               both                                  416, 419
scripts/check_shape.py:65                      substrate_boundary                    419
scripts/mutate_changed.sh:20,78                session_errors, in comments           416
scripts/fetch-python-runtime.sh:211            substrate.models.token_count          402
scripts/sync-kernel.sh:279                     substrate.models.token_count          403
harness/file_service_parity.ts:4897            substrate_boundary                    417
harness/shakeout/handoff_live.ts:86,102        substrate_boundary                    417
harness/shakeout/topologies_live.ts:179        substrate_boundary                    417
tests/test_harness_embedded_python.py:16       substrate_boundary, in a pattern      417
tests/test_observation_tool.py:25              both                                  416, 419
tests/orchestration/test_modules_import_alone.py:20  substrate_boundary              419
tests/test_assay_report_route.py:4             substrate.evaluation, in words        406
WORKING_AGREEMENT.md                           263 (411); 429, 438 (416, 419);
                                               235, 236, 239, 276, 413 (419)
scripts/baselines/names.json, private_imports.json   substrate's files, by cards 137 and 186
```

- **S5. `examples` as a folder or a word.** `git grep -nP '\bexamples\b'` over code, shell text and settings: `launch/builders.py:43,68` and two scripts give a package as a string (411); `scripts/install-local-substrate.sh:86,87,166,179` (401); `scripts/fetch-python-runtime.sh:64,71,174,177,232,254` (402); `scripts/sync-kernel.sh:235` (403); `scripts/release.sh:50` and `electron/main/build_commits.ts:58` (404); `tests/test_runtime_packaging.py:131,153` (402); `tests/test_sync_kernel.py:93,179` (403); `launch/README.md` and `WORKING_AGREEMENT.md:263` (411). The extra `examples` stands in `pyproject.toml:6`, `fetch-python-runtime.sh:104` and `sync-kernel.sh:324`, and stays.
- **S6. `monkeypatch` targets.** `git grep -nP 'monkeypatch\.setattr\(\s*"'`: eight targets named in a string, none of substrate.

### Found by reading

| Where | What | Card |
| --- | --- | --- |
| `.importlinter:53` | a forbidden module that does not exist since card 113, which import-linter passes over | 410 |
| `substrate_boundary.py:101` | a second `session_topology`, which takes the settings by name and builds the configuration | 414, 418, 419 |
| `substrate_boundary.py:138` | `api`, a namespace of 25 names, 24 of them public in `substrate` | 419 |
| `tests/test_substrate_import_boundary.py` | forbids a root module what this group asks of it | 419 |
| `sync-kernel.sh:259` | the signed bundle was compared for `substrate` alone, and the examples never there | 403 |
| `test_installed_substrate_boundary.py:147` | asks of each loaded module of `substrate` that it is the installed one; the tools and the models would have left that check with their packages | 401 |

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 401 | the-install-is-checked-package-by-package | superseded | replaced by 1143–1145 | not built |
| 1143 | the-install-fixture-links-its-interpreter | fix | `test_installed_substrate_boundary.py` | 186 |
| 1144 | the-installer-checks-every-wheel-package | finish | `install-local-substrate.sh` | 1143 |
| 1145 | the-boundary-test-checks-every-wheel-package | finish | `test_installed_substrate_boundary.py` | 1143, 1144 |
| 402 | the-bundled-runtime-holds-every-package | finish | `fetch-python-runtime.sh`, its test | 1145 |
| 403 | an-update-compares-every-package | finish | `sync-kernel.sh`, its test | 1145, 402 |
| 404 | uncommitted-example-topologies-are-seen | finish | `release.sh`, `build_commits.ts` | 1145 |
| 405 | the-home-of-substrate-is-a-public-name | retarget | 20 files by command | 1145 |
| 406 | the-assay-page-reads-the-assay-package | retarget | `substrate_boundary.py`, a test | 1145 |
| 407 | the-app-imports-the-language-models-package | retarget | 98 files by command | 388, 389, 1145 |
| 408 | the-app-imports-the-tools-package | retarget | `listings.py`, `run_topology.py`; the rest by command | 386–388, 407 |
| 409 | the-tests-import-the-testing-package | retarget | 76 files by command; `.importlinter` | 391, 1145, 408 |
| 410 | the-app-imports-the-command-line-package | retarget | three files by command; `.importlinter` | 1145, 409 |
| 411 | the-app-starts-the-example-topologies-by-their-name | retarget | seven files by command; two documents | 1145, 407 |
| 412 | the-terminal-reads-the-sessions-tool-events | retarget | `chat_stream.py`, `test_kind_names.py`; a baseline entry | 393 |
| 413 | the-demo-records-come-from-the-tool-loop | retarget | `demo_topologies.py`, `substrate_boundary.py` | 392, 1145, 410, 411 |
| 414 | the-generated-names-come-from-their-homes | retarget | `gen_kinds.py` | 392, 407, 408 |
| 415 | each-word-of-a-refusal-has-its-home | move | `exchange.py`, `lifecycle.py`; `session_errors.py` | 1145 |
| 416 | the-module-of-session-errors-goes | remove | `session_errors.py`; six importers by command; the settings | 415 |
| 417 | the-gates-read-a-record-with-substrate | retarget | three gates, a test | 1145 |
| 418 | the-install-test-runs-a-session-by-its-own-names | retarget | `test_installed_substrate_boundary.py` | 1145, 407 |
| 419 | each-name-is-imported-from-its-own-home | remove | `substrate_boundary.py`; its importers by command; the settings | 405–418 |
| 420 | two-contracts-hold-what-the-app-may-import | add | `.importlinter` | 393, 409–411, 419 |

`.importlinter` is changed by 409, 410, 419 and 420; `substrate_boundary.py` by 406 to 411 and 413; `test_installed_substrate_boundary.py` by 1143, 1145 and 418; `test_kind_names.py` by 412 and then by the command of 419; `WORKING_AGREEMENT.md` by 411, 416 and 419. Each in that order.

## Coverage of the 252 files

The list of `CHUNKS.md` was compared with the files the searches find:

- 232 hold an import a card of this group rewrites by command.
- Eight are changed by hand: `command_line/chat_stream.py` (412), `scripts/check_complexity.py` and `check_dead_code.py` (416, 419), `scripts/check_shape.py` (419), `tests/orchestration/test_modules_import_alone.py` (419), `tests/test_harness_embedded_python.py` (417), `tests/test_observation_tool.py` (416, 419) and `tests/test_substrate_import_boundary.py` (419).
- Twelve named only the tool loop, and cards 381 to 393 moved them. This group does not change them: `topologies/session/events.py`, `predicates.py`, `triggers/factories.py`, `views/projections.py`, `views/turn_state.py`, `prompt_assembly/model_prompt.py`, `session_records/context_slice.py`, `handoff_measure.py` and `session_record.py`, and in `tests/orchestration/session/` `test_defect_turn_state_view.py`, `test_session_record_turns.py` and `test_turn_state_advance.py`.

No file outside the list holds such an import. Outside it, the group changes the four packing scripts, `electron/main/build_commits.ts`, the three gates of card 417, `tests/test_runtime_packaging.py`, `tests/test_sync_kernel.py`, `tests/orchestration/session/test_tool_progress.py` (card 389 writes it, 407 changes it), the settings of S4, one entry of `scripts/dead_code_baseline.json` (412), `launch/README.md` and `WORKING_AGREEMENT.md`.

Assertions that go, each under C12 and named in its card with what still holds them: three of `test_kind_names.py` (412), two of `test_installed_substrate_boundary.py` (418), and the two tests of `test_substrate_import_boundary.py`, which ask the same of every root module now (419).

## Cross-package

For the groups that follow:

- **`closing`** can take out every old path the five decks list: after card 419 no Python, shell text or TypeScript of the app names one. With `src/substrate/testing_support/` it also takes `testing_support` out of `scripts/fetch-python-runtime.sh` (the function `is_test_helper` and the comment above the gate) and out of `tests/test_runtime_packaging.py`. The three packing scripts read the packages from the wheel's list in substrate's `pyproject.toml`, so when `"examples"` leaves that list they follow.
- **`app-errors-and-commands`** finds `SESSION_DELETED`, `SESSION_ENDED_MID_TURN` and `FRESH_SESSION_NEVER_OPENED` in `daemon/sessions/lifecycle.py`, and `RECORD_TORN` in `daemon/exchange.py`.
- **`session-forms`** finds four tests that patch `_session_topology_factory` and call `session_topology(config=SessionConfig(…))`: `test_quit_clocks_519.py`, `test_quit_queued_turn_699.py`, `test_end_interrupts_running_turn_107.py` and `test_shutdown_interrupts_running_turn_101.py`.
- **`backend`**: the new contracts name `daemon`, `daemon.app_state` and `launch`. `launch/README.md` still tells of a `delegate` tool at a path the code has left.
- **`app-scripts`**: `gen_kinds.py` still imports inside its functions. The four packing scripts and `demo_topologies.py` move with `scripts/`.
- **`harness`**: `harness/shakeout/prompt_after_change.py`, `fixtures/write_session_shapes.py` and the two scene modules import from `substrate` and the session directly. `prompt_after_change.py` no longer needs its line of `sys.path`.
- **`window-move`**: the comment at the top of `web/views/workspace_calls.ts` names `substrate/topologies/tool_loop/tools.py`, a file gone long before this pass.

## Gaps in the plan that were filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| How a script "names every package of the wheel" | it reads `tool.hatch.build.targets.wheel.packages` of substrate's `pyproject.toml` | rules 12 and 16: the list has one home. Writing the names into three scripts would need `closing` to change each |
| Where the digest of each package stands | `packages_sha256` in the stamp of the install and in `KERNEL_SOURCE`, beside the fields the stamp has | rule 16; the old fields keep their meaning |
| How the two root modules' importers move | by one command, over every importer at once | direction 25 |
| The home of `substrate_home` | `substrate`, not `substrate.utils` | the form: "it stays a public name of `substrate`"; the contract `public-names-only` closes `utils` |
| What becomes of the test that held the root modules to the boundary | it holds them to the list of the contract `public-names-only`, which import-linter cannot apply to them | `WORKING_AGREEMENT.md:18`, "by its public names only"; rule 12 |
| Whether `harness/` and `scripts/` stand among the sources of the new contract | they do | the form: "nothing in the app's Python" |
| When the two contracts of the form are added | here, last | `DECK-session-events.md`, "Cross-package" |

## To report

- **Three packing scripts and their tests have not been run as the cards leave them.** The writer set out to copy them to the scratch folder, make the edits there and run the three test files. The session's permission check refused the command, and the brief forbids applying a card to a copy of the tree, so it was not tried another way. Their edits were checked by reading, and cards 401 to 403 say so. The build is their first run.
- **The writer came close to that rule once.** To check the command of card 419, its functions ran over the 70 importers in memory. The rewritten text of `server.py` and 11 modules of `daemon/` was written to the scratch folder, for mypy to read in place of the files. No tree was copied, and nothing was written in the repository.
- **`npm run build`'s mypy passes at `c8944615`** in the environment that stands installed, where `DECK-session-events.md` reports five failures. The cards run it as the build does.

## How it was read, and the probes

Read whole with Read: the standard and its template, the runbook, the directions, the plan, the checklist, both forms, `CHUNKS.md`, the five decks (`DECK-example-topologies.md` twice, the second time after its correction), and of the kit `README.md`, `TECHNIQUES.md`, `ADDENDUMS.md`, `ADDENDUM_PROMPT.md`, the two `process-not-prompt` files and the card template. The rest of the kit was read whole with `cat`, and its `AGENTS.md` and `CLAUDE.md` as the session loads them. Read whole with Read: every file a card changes by hand, but for these, read with `cat` or at the lines a card quotes: `harness/shakeout/topologies_live.ts`, `harness/file_service_parity.ts`, `electron-builder.config.js`, `.jscpd.json`, `setup.cfg`, `scripts/check_complexity.py`, `check_dead_code.py`, `check_shape.py`, `mutate_changed.sh`, `server.py` and `launch/README.md`. `WORKING_AGREEMENT.md` was read in its rules and in every row that names a file changed by hand. Of the earlier cards, read whole: 013, 014, 061, 112, 113, 137, 161, 171, 178, 186, 381, 382 and 388 to 394. Of the others only their rows in the decks. The files a command changes were not read; the searches below hold their import lines.

Probes, in the scratch folder `app-imports/`:

- The command of card 419, in memory, over the 70 importers it rewrites: none names the boundary or `api` afterwards, no name it imports is bound a second time, and ruff finds nothing. `demo_topologies.py`, as card 413 leaves it, gives the three imports it should. With today's paths in place of the new packages, mypy takes the rewritten daemon, and `server` and each module of `daemon/` import alone.
- vulture 2.16 read the files the dead-code gate scans, from memory, as each of cards 405 to 419 leaves them, after 381 to 393, and its findings were compared with the baseline both ways. One name changes: `ParkReason.FINAL_ANSWER` loses its last use in 412, which holds it in the baseline. After each card nothing is new and nothing is stale. Cards 401 to 404, 417, 418 and 420 change no Python the gate scans, and no card changes an import or an export of the TypeScript knip reads. The review found the name; the first probes had not run this gate.
- import-linter, on two small packages typed for it: a contract with `allow_indirect_imports`, a forbidden package that is not a root, and an ignored import of one module passes, and fails on an import of another.
- The line that reads the wheel's packages, and the `case` that passes over them, in the bash of macOS, 3.2.57, against the real `pyproject.toml`.
- Each old block the cards quote was looked up in its file. All stand there once, but for the blocks of 414 and 419 that cards 392 and 416 write, and the two a card names as standing twice.

No card was applied to any copy of the tree, and no test was run.

## The output of the searches

### S1

```
command_line/builder.py:23:    from substrate.installation.home import substrate_home
command_line/bundle.py:18:    from substrate.installation.home import substrate_home
command_line/chat_stream.py:14:from substrate.topologies.tool_loop.events import FINAL_ANSWER, TOOL_CALL, TOOL_RESULT
command_line/configuration.py:14:    from substrate.installation.home import substrate_home
command_line/daemon_client.py:46:    from substrate.installation.home import substrate_home
daemon/app_state.py:18:from substrate.cli.interpreter import own_interpreter_env
launch/builders.py:17:from substrate.topologies.code_review import DEFAULT_ROLES
scripts/assay_length_drift.py:33:from substrate.models.ollama.responder import OllamaResponder
scripts/gen_ci_records.py:19:from substrate.testing_support.calculator import CALCULATOR  # noqa: E402
scripts/gen_parked_session_record.py:36:from substrate.models.deterministic_responder import DeterministicResponder
scripts/gen_parked_session_record.py:47:from substrate.testing_support.calculator import CALCULATOR  # noqa: E402
scripts/run_best_of_n_verified.py:16:from substrate.models.ollama.responder import OllamaResponder  # noqa: E402
scripts/run_fanout_review.py:16:from substrate.models.ollama.responder import OllamaResponder  # noqa: E402
scripts/run_fanout_review.py:18:from substrate.topologies.code_review import DEFAULT_ROLES  # noqa: E402
scripts/run_research_sweep.py:16:from substrate.models.ollama.responder import OllamaResponder  # noqa: E402
substrate_boundary.py:11:from substrate.models.command_line.responder import CommandLineResponder
substrate_boundary.py:12:from substrate.models.deterministic_responder import DeterministicResponder
substrate_boundary.py:13:from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage
substrate_boundary.py:14:from substrate.models.ollama.connection import ollama_base_url
substrate_boundary.py:15:from substrate.models.ollama.responder import OllamaResponder
substrate_boundary.py:38:from substrate.cli.interpreter import release_python_home
substrate_boundary.py:39:from substrate.evaluation.assay_format import (
substrate_boundary.py:51:from substrate.testing_support.assertions import assert_event, assert_no_event
substrate_boundary.py:53:from substrate.topologies.code_review import DEFAULT_ROLES
substrate_boundary.py:66:from substrate.topologies.tool_loop.events import (
substrate_boundary.py:89:from substrate.topologies.tool_loop.model_step import model_step
substrate_boundary.py:90:from substrate.topologies.tool_loop.topology import tool_loop_topology
substrate_boundary.py:91:from substrate.tools.background_tasks import TaskStatus, TaskTable
substrate_boundary.py:94:from substrate.tools.suite import file_and_shell_suite
substrate_boundary.py:95:from substrate.tools.tool import Tool
tests/orchestration/applications/test_builders.py:15:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/applications/test_builders.py:16:from substrate.topologies.code_review import DEFAULT_ROLES
tests/orchestration/applications/test_golden_master.py:12:from substrate.testing_support.time_budget import run_as_recorded
tests/orchestration/applications/test_shipped_manifests.py:59:    from substrate.topologies.code_review import DEFAULT_ROLES
tests/orchestration/background_work/test_background_bash_real_model.py:23:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/background_work/test_background_bash_real_model.py:26:from substrate.tools.background_tasks import TaskTable
tests/orchestration/background_work/test_background_bash_real_model.py:27:from substrate.installation.home import substrate_home
tests/orchestration/background_work/test_background_bash_real_model.py:28:from substrate.tools.suite import file_and_shell_suite
tests/orchestration/background_work/test_background_four_steps.py:12:from substrate.testing_support.tool_arguments import positional
tests/orchestration/background_work/test_background_four_steps.py:13:from substrate.tools.background_tasks import TaskTable
tests/orchestration/background_work/test_background_four_steps.py:14:from substrate.tools.shell_tool import (
tests/orchestration/background_work/test_background_four_steps.py:22:from substrate.installation.home import substrate_home
tests/orchestration/background_work/test_background_notice.py:17:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/background_work/test_background_notice.py:22:from substrate.tools.suite import file_and_shell_suite
tests/orchestration/background_work/test_background_notice.py:24:from substrate.tools.shell_tool import Bash, BashStop, bash, bash_stop
tests/orchestration/background_work/test_background_notice.py:25:from substrate.tools.background_tasks import TaskTable
tests/orchestration/background_work/test_background_notice.py:26:from substrate.installation.home import substrate_home
tests/orchestration/background_work/test_background_notice.py:27:from substrate.testing_support.responders import arespond_respond_to
tests/orchestration/background_work/test_background_notice.py:29:from substrate.testing_support.tool_arguments import positional
tests/orchestration/background_work/test_background_notice_real_model.py:19:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/background_work/test_background_notice_real_model.py:22:from substrate.tools.background_tasks import TaskTable
tests/orchestration/background_work/test_background_notice_real_model.py:23:from substrate.installation.home import substrate_home
tests/orchestration/background_work/test_background_notice_real_model.py:24:from substrate.tools.suite import file_and_shell_suite
tests/orchestration/background_work/test_background_work.py:17:from substrate.testing_support.tool_arguments import positional
tests/orchestration/background_work/test_background_work.py:18:from substrate.tools.shell_tool import Bash, bash
tests/orchestration/background_work/test_session_end_stops_tasks.py:8:from substrate.tools.background_tasks import TaskTable
tests/orchestration/background_work/test_session_end_stops_tasks.py:9:from substrate.tools.shell_tool import Bash, bash
tests/orchestration/background_work/test_session_end_stops_tasks.py:10:from substrate.installation.home import substrate_home
tests/orchestration/background_work/test_session_end_stops_tasks.py:12:from substrate.testing_support.tool_arguments import positional
tests/orchestration/background_work/test_session_end_stops_tasks.py:16:    from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/background_work/test_task_table_owner.py:18:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/background_work/test_task_table_owner.py:24:from substrate.tools import background_tasks
tests/orchestration/background_work/test_task_table_owner.py:25:from substrate.tools.background_tasks import TaskTable
tests/orchestration/background_work/test_task_table_owner.py:26:from substrate.installation.home import substrate_home
tests/orchestration/background_work/test_task_table_owner.py:27:from substrate.tools.suite import file_and_shell_suite
tests/orchestration/background_work/test_task_table_owner.py:29:from substrate.testing_support.background_task_start import start_background_task
tests/orchestration/bundles/test_guidance_levels.py:23:from substrate.models.token_count import count_tokens
tests/orchestration/command_line/test_handoff_verb.py:14:from substrate.testing_support.responders import plain_respond_to
tests/orchestration/command_line/test_language_verb.py:15:from substrate.testing_support.responders import plain_respond_to
tests/orchestration/delegation/test_delegate_arguments.py:28:from substrate.tools.tool_arguments import decode_arguments, ollama_tools, parse_tool_call
tests/orchestration/delegation/test_delegate_arguments.py:29:from substrate.testing_support.tool_arguments import mask_root
tests/orchestration/delegation/test_delegate_arguments.py:30:from substrate.testing_support.tool_arguments import observe
tests/orchestration/delegation/test_delegate_child_session.py:17:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/delegation/test_delegate_child_session.py:24:from substrate.tools.background_tasks import TaskTable
tests/orchestration/delegation/test_delegate_child_session.py:25:from substrate.installation.home import substrate_home
tests/orchestration/delegation/test_delegate_child_session.py:26:from substrate.tools.suite import file_and_shell_suite
tests/orchestration/delegation/test_delegate_child_session.py:29:from substrate.testing_support.tool_arguments import cancel_ctx, run_decoded
tests/orchestration/delegation/test_delegate_reaches_an_ended_or_vanished_session.py:20:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/delegation/test_delegate_reaches_an_ended_or_vanished_session.py:27:from substrate.testing_support.tool_arguments import run_decoded
tests/orchestration/delegation/test_delegate_schema.py:31:from substrate.tools.tool_arguments import named_to_positional, ollama_tools
tests/orchestration/delegation/test_delegate_schema.py:32:from substrate.testing_support.tool_arguments import run_decoded
tests/orchestration/delegation/test_delegate_standing_real_model.py:49:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/delegation/test_delegate_to_named_session.py:16:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/delegation/test_delegate_to_named_session.py:22:from substrate.testing_support.tool_arguments import run_decoded
tests/orchestration/delegation/test_delegate_via_standing_session.py:33:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/delegation/test_delegate_via_standing_session.py:40:from substrate.testing_support.tool_arguments import run_decoded
tests/orchestration/drivers/test_command_line_context_tokens.py:17:from substrate.models.command_line.responder import CommandLineResponder
tests/orchestration/drivers/test_context_tokens_cache.py:20:from substrate.models.exceptions import IntrospectionUnavailableError
tests/orchestration/drivers/test_context_tokens_cache.py:21:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/drivers/test_context_tokens_lookup_real_model.py:28:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/drivers/test_context_window.py:14:from substrate.models.command_line.responder import CommandLineResponder
tests/orchestration/fixtures/session_ci_topology.py:32:from substrate.tools.tool import Tool
tests/orchestration/fixtures/session_ci_topology.py:43:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/inputs/test_cancel_wait.py:25:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/inputs/test_cancel_wait.py:26:from substrate.testing_support import runtime_faults
tests/orchestration/language/test_language_lines.py:26:from substrate.testing_support.responders import plain_respond_to
tests/orchestration/language/test_language_producer.py:25:from substrate.testing_support.assertions import normalize, pin_frames
tests/orchestration/language/test_language_producer.py:26:from substrate.testing_support.responders import plain_respond_to
tests/orchestration/language/test_language_view.py:19:from substrate.testing_support.responders import plain_respond_to
tests/orchestration/mcp_channel/test_mcp_channel.py:19:from substrate.models.command_line.stream_parsers import (
tests/orchestration/mcp_channel/test_mcp_channel.py:29:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/mcp_channel/test_mcp_channel.py:30:from substrate.tools.background_tasks import TaskTable
tests/orchestration/mcp_channel/test_mcp_channel.py:31:from substrate.installation.home import substrate_home
tests/orchestration/mcp_channel/test_mcp_channel.py:32:from substrate.tools.suite import file_and_shell_suite
tests/orchestration/mcp_channel/test_mcp_channel.py:34:from substrate.testing_support.assertions import normalize, pin_frames
tests/orchestration/prompts/test_compaction_clearing.py:22:from substrate.tools.tool import Tool, ToolContext
tests/orchestration/prompts/test_compaction_clearing.py:25:from substrate.testing_support.responders import plain_respond_to
tests/orchestration/prompts/test_compaction_counts_the_tools.py:17:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/prompts/test_compaction_counts_the_tools.py:18:from substrate.models.token_count import count_tokens
tests/orchestration/prompts/test_compaction_counts_the_tools.py:19:from substrate.tools.tool import Tool, ToolContext
tests/orchestration/prompts/test_compaction_follows_the_window.py:13:from substrate.testing_support.responders import plain_respond_to
tests/orchestration/prompts/test_compaction_real_drivers.py:27:from substrate.models.command_line.responder import CommandLineResponder
tests/orchestration/prompts/test_compaction_real_drivers.py:28:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/prompts/test_compaction_real_drivers.py:29:from substrate.models.command_line.stream_parsers import (
tests/orchestration/prompts/test_compaction_real_drivers.py:36:from substrate.tools.background_tasks import TaskTable
tests/orchestration/prompts/test_compaction_real_drivers.py:37:from substrate.installation.home import substrate_home
tests/orchestration/prompts/test_compaction_real_drivers.py:38:from substrate.tools.suite import file_and_shell_suite
tests/orchestration/prompts/test_continued_as_history.py:18:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/prompts/test_environment_baseline.py:20:from substrate.testing_support.responders import channel_respond_to
tests/orchestration/prompts/test_fragment_source_failure.py:24:from substrate.testing_support.assertions import normalize, pin_frames
tests/orchestration/prompts/test_harness_prompt_measured.py:20:from substrate.models.command_line.responder import CommandLineResponder
tests/orchestration/prompts/test_history_by_reference.py:22:from substrate.testing_support.responders import plain_respond_to
tests/orchestration/prompts/test_length_tone_real_model.py:19:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/prompts/test_old_continuation_as_history.py:22:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/prompts/test_prompt_built_once.py:21:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/prompts/test_prompt_built_once.py:22:from substrate.testing_support.responders import plain_respond_to
tests/orchestration/prompts/test_prompt_composition_real_model.py:31:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/prompts/test_prompt_composition_real_model.py:33:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/prompts/test_prompt_window.py:20:from substrate.models.token_count import count_tokens
tests/orchestration/prompts/test_prompt_window.py:26:from substrate.testing_support.responders import plain_respond_to
tests/orchestration/prompts/test_reminder_line_and_session_changed.py:22:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/prompts/test_reminder_line_and_session_changed.py:23:from substrate.testing_support.responders import plain_respond_to
tests/orchestration/prompts/test_seed_alone_exceeds.py:23:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/prompts/test_seed_alone_exceeds.py:24:from substrate.testing_support.assertions import assert_event
tests/orchestration/prompts/test_session_compaction_real_model.py:36:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/prompts/test_session_open_fragments.py:20:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/prompts/test_system_channel.py:19:from substrate.models.model_call import ModelRequest
tests/orchestration/prompts/test_system_channel.py:20:from substrate.testing_support.responders import channel_respond_to, plain_respond_to
tests/orchestration/prompts/test_token_scale.py:19:from substrate.models.command_line.responder import CommandLineResponder
tests/orchestration/prompts/test_token_scale.py:22:from substrate.models.token_count import CLAUDE_FACTOR, count_tokens
tests/orchestration/prompts/test_token_scale.py:24:from substrate.testing_support.claude_token_texts import CODE, PROSE, SEED
tests/orchestration/prompts/test_tool_outputs_sent_once.py:20:from substrate.tools.tool import Tool, ToolContext
tests/orchestration/prompts/test_tool_outputs_sent_once.py:21:from substrate.testing_support.responders import plain_respond_to
tests/orchestration/registry/test_append_event.py:16:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/registry/test_append_event.py:25:from substrate.testing_support.responders import arespond_respond_to
tests/orchestration/registry/test_interrupt_pending.py:22:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/registry/test_interrupt_pending.py:23:from substrate.testing_support import runtime_faults
tests/orchestration/registry/test_registry_consolidated.py:22:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/registry/test_registry_consolidated.py:23:from substrate.models.model_call import ModelRequest, ModelResponse, joined_prompt
tests/orchestration/registry/test_registry_core.py:24:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/registry/test_running_handles.py:22:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/registry/test_running_handles.py:23:from substrate.testing_support import runtime_faults
tests/orchestration/registry/test_turn_lock_timeout.py:17:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_attachments.py:15:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_defect_run_report_git_failure.py:16:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_defect_run_report_git_failure.py:17:from substrate.tools.background_tasks import TaskTable
tests/orchestration/session/test_defect_run_report_git_failure.py:18:from substrate.tools.suite import file_and_shell_suite
tests/orchestration/session/test_defect_run_report_git_failure.py:19:from substrate.installation.home import substrate_home
tests/orchestration/session/test_defect_seed_warning_fraction.py:10:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_defect_seed_warning_fraction.py:11:from substrate.models.token_count import count_tokens
tests/orchestration/session/test_defect_turn_state_view.py:19:from substrate.topologies.tool_loop.events import ToolResult
tests/orchestration/session/test_harness_calls_recorded.py:8:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/session/test_harness_calls_recorded.py:9:from substrate.models.command_line.stream_parsers import CURSOR_STREAM_JSON
tests/orchestration/session/test_harness_calls_recorded.py:13:from substrate.testing_support.harness_stream_replay import replaying
tests/orchestration/session/test_harness_reasoning_frames.py:10:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/session/test_harness_reasoning_frames.py:11:from substrate.models.command_line.stream_parsers import (
tests/orchestration/session/test_harness_reasoning_frames.py:19:from substrate.testing_support.claude_harness_lines import CLAUDE_LINES, FINAL, INTERIM, THINKING
tests/orchestration/session/test_interrupt_during_bootstrap.py:11:from substrate.testing_support import runtime_faults
tests/orchestration/session/test_interrupt_during_bootstrap.py:14:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_interrupt_end_to_end.py:29:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_interrupt_end_to_end.py:33:from substrate.tools.tool import Tool, ToolContext
tests/orchestration/session/test_interrupt_end_to_end.py:34:from substrate.testing_support.assertions import normalize, pin_frames
tests/orchestration/session/test_kind_names.py:16:from substrate.topologies.tool_loop.events import (
tests/orchestration/session/test_model_thinking.py:26:from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage
tests/orchestration/session/test_native_streaming_frames.py:12:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/session/test_native_streaming_frames.py:16:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/session/test_reply_and_return.py:20:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_reply_and_return.py:23:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/session/test_reply_and_return.py:24:from substrate.tools.background_tasks import TaskTable
tests/orchestration/session/test_reply_and_return.py:25:from substrate.installation.home import substrate_home
tests/orchestration/session/test_reply_and_return.py:26:from substrate.tools.suite import file_and_shell_suite
tests/orchestration/session/test_reply_and_return.py:28:from substrate.testing_support.responders import plain_respond_to
tests/orchestration/session/test_reply_usage_real_model.py:19:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/session/test_reply_usage_real_model.py:22:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/session/test_respond_streaming_frames.py:14:from substrate.models.model_capabilities import VisionCapable
tests/orchestration/session/test_respond_streaming_frames.py:15:from substrate.models.ollama.responder import OllamaResponder, ToolStreamEvent
tests/orchestration/session/test_respond_streaming_frames.py:16:from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage
tests/orchestration/session/test_respond_streaming_frames.py:20:from substrate.tools.tool import Tool
tests/orchestration/session/test_respond_streaming_frames.py:21:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/session/test_run_sequence.py:13:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_sandboxed_tool_execution_real_model.py:14:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/session/test_sandboxed_tool_network_real_model.py:15:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/session/test_sandboxed_tool_network_real_model.py:18:from substrate.tools.background_tasks import TaskTable
tests/orchestration/session/test_sandboxed_tool_network_real_model.py:19:from substrate.installation.home import substrate_home
tests/orchestration/session/test_sandboxed_tool_network_real_model.py:20:from substrate.tools.suite import file_and_shell_suite
tests/orchestration/session/test_sandboxed_tool_read_real_model.py:15:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/session/test_sandboxed_tool_spawn_real_model.py:20:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_sandboxed_tool_spawn_real_model.py:21:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/session/test_sandboxed_tool_write_real_model.py:14:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/session/test_session_continued.py:17:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_session_declared.py:27:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_session_declared.py:31:from substrate.topologies.tool_loop.events import FinalAnswer, ToolCall, ToolResult
tests/orchestration/session/test_session_declared.py:32:from substrate.topologies.tool_loop.tool_runner import tool_runner
tests/orchestration/session/test_session_declared.py:33:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/session/test_session_errors_name_the_value.py:6:from substrate.testing_support.exception_repr_sites import sites_writing_a_repr
tests/orchestration/session/test_session_exit_no_model_call.py:16:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_session_exit_no_model_call.py:17:from substrate.models.model_call import ModelRequest, ModelResponse
tests/orchestration/session/test_session_producers.py:19:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_session_producers.py:24:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/session/test_session_record_turns.py:44:from substrate.topologies.tool_loop.events import FinalAnswer
tests/orchestration/session/test_session_scripted_record.py:25:from substrate.testing_support.assertions import assert_event, assert_sequence
tests/orchestration/session/test_session_started_instrument.py:16:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_session_topology_failure_modes.py:32:from substrate.tools.tool import Tool, ToolContext
tests/orchestration/session/test_session_topology_failure_modes.py:33:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/session/test_session_topology_failure_modes.py:34:from substrate.testing_support.responders import arespond_respond_to
tests/orchestration/session/test_session_topology_order.py:13:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_session_topology_order.py:14:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/session/test_session_topology_refuses_all_completed.py:20:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_session_topology_scripted_turns.py:26:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_session_topology_scripted_turns.py:27:from substrate.testing_support.assertions import assert_event, assert_no_event
tests/orchestration/session/test_session_topology_scripted_turns.py:30:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/session/test_session_topology_three_turns.py:44:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_session_topology_three_turns.py:45:from substrate.testing_support.assertions import assert_event, assert_no_event, assert_sequence
tests/orchestration/session/test_session_topology_three_turns.py:49:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/session/test_session_turn_numbering.py:18:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_settings_change.py:25:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_settings_change.py:28:from substrate.testing_support.assertions import normalize, pin_frames
tests/orchestration/session/test_termination_set_once.py:12:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_termination_set_once.py:18:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/session/test_trigger_names.py:16:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_trigger_names.py:25:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/session/test_turn_failure_state.py:21:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session/test_turn_failure_state.py:24:from substrate.testing_support.responders import arespond_respond_to
tests/orchestration/session/test_turn_returns_once_under_streaming_guard.py:11:from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage
tests/orchestration/session/test_turn_returns_once_under_streaming_guard.py:14:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/session/test_turn_state_advance.py:58:from substrate.topologies.tool_loop.events import ToolCall, ToolResult
tests/orchestration/session_runs/test_build.py:16:from substrate.testing_support.tool_arguments import run_decoded
tests/orchestration/session_runs/test_build.py:18:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session_runs/test_callers_hold.py:18:from substrate.testing_support.tool_arguments import run_decoded
tests/orchestration/session_runs/test_callers_hold.py:20:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session_runs/test_callers_hold.py:31:from substrate.tools.tool import Tool, ToolContext
tests/orchestration/session_runs/test_callers_hold.py:32:from substrate.tools.background_tasks import TaskTable
tests/orchestration/session_runs/test_callers_hold.py:33:from substrate.installation.home import substrate_home
tests/orchestration/session_runs/test_callers_hold.py:34:from substrate.tools.suite import file_and_shell_suite
tests/orchestration/session_runs/test_review.py:14:from substrate.testing_support.tool_arguments import run_decoded
tests/orchestration/session_runs/test_review.py:16:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session_runs/test_review.py:240:    from substrate.tools.tool_arguments import named_to_positional
tests/orchestration/session_runs/test_run_build_review_arguments.py:30:from substrate.tools.tool import Tool
tests/orchestration/session_runs/test_run_build_review_arguments.py:31:from substrate.tools.tool_arguments import decode_arguments, ollama_tools, schema_for
tests/orchestration/session_runs/test_run_build_review_arguments.py:32:from substrate.testing_support.tool_arguments import mask_root
tests/orchestration/session_runs/test_run_build_review_arguments.py:35:from substrate.testing_support.tool_argument_tables import pair, table_rows
tests/orchestration/session_runs/test_run_session.py:16:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session_runs/test_run_session.py:20:from substrate.tools.background_tasks import TaskTable
tests/orchestration/session_runs/test_run_session.py:21:from substrate.installation.home import substrate_home
tests/orchestration/session_runs/test_run_session.py:22:from substrate.tools.suite import file_and_shell_suite
tests/orchestration/session_runs/test_run_table_ownership.py:20:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/session_runs/test_run_table_ownership.py:32:from substrate.tools.background_tasks import TaskTable
tests/orchestration/session_runs/test_run_table_ownership.py:33:from substrate.installation.home import substrate_home
tests/orchestration/session_runs/test_run_table_ownership.py:34:from substrate.tools.suite import file_and_shell_suite
tests/orchestration/session_runs/test_run_table_ownership.py:38:from substrate.testing_support.tool_arguments import run_decoded
tests/orchestration/session_runs/test_tools_say_what_comes_next.py:11:from substrate.testing_support.tool_arguments import run_decoded
tests/orchestration/skills/test_dellm.py:18:from substrate.testing_support.tool_arguments import run_decoded
tests/orchestration/skills/test_dellm.py:25:from substrate.testing_support.responders import plain_respond_to
tests/orchestration/skills/test_skill_arguments.py:23:from substrate.tools.tool_arguments import (
tests/orchestration/skills/test_skill_arguments.py:31:from substrate.testing_support.tool_argument_tables import pair, table_rows
tests/orchestration/support/ci_session.py:10:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/support/model_call_stubs.py:8:from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage
tests/orchestration/support/sandbox.py:19:from substrate.tools.tool import Tool, ToolContext
tests/orchestration/support/sandbox.py:20:from substrate.tools.file_tools import (
tests/orchestration/support/sandbox.py:34:from substrate.tools.shell_tool import Bash
tests/orchestration/support/sandbox.py:35:from substrate.tools.background_tasks import TaskTable
tests/orchestration/support/sandbox.py:36:from substrate.installation.home import substrate_home
tests/orchestration/support/sandbox.py:37:from substrate.tools.suite import file_and_shell_suite
tests/orchestration/support/session_turns.py:12:from substrate.testing_support.responders import plain_respond_to
tests/orchestration/support/slow_predicate.py:15:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/support/slow_predicate.py:16:from substrate.testing_support.calculator import CALCULATOR
tests/orchestration/support/tool_argument_calls.py:8:from substrate.testing_support.tool_arguments import outcome, run_decoded
tests/orchestration/support/tool_argument_calls.py:9:from substrate.tools.tool import Tool
tests/orchestration/support/tool_argument_calls.py:10:from substrate.tools.tool_arguments import parse_tool_call
tests/orchestration/tools/test_count_arguments.py:14:from substrate.testing_support.tool_arguments import run_decoded
tests/orchestration/tools/test_count_arguments.py:15:from substrate.tools.record_tools import INSPECT_RECORD_SCHEMA, make_inspect_record
tests/orchestration/tools/test_list_tools.py:15:from substrate.testing_support.tool_arguments import run_decoded
tests/orchestration/tools/test_run_topology.py:42:from substrate.testing_support.tool_arguments import run_decoded
tests/orchestration/tools/test_substrate_tool_arguments.py:31:from substrate.testing_support.tool_arguments import at_root, mask_root, outcome, run_decoded
tests/orchestration/tools/test_substrate_tool_arguments.py:32:from substrate.tools import record_tools
tests/orchestration/tools/test_substrate_tool_arguments.py:33:from substrate.tools.record_tools import InspectRecordArgs
tests/orchestration/tools/test_substrate_tool_arguments.py:34:from substrate.tools.tool import Tool
tests/orchestration/tools/test_substrate_tool_arguments.py:35:from substrate.tools.tool_arguments import (
tests/orchestration/tools/test_substrate_tools_comprehension_real_model.py:15:from substrate.models.ollama.responder import OllamaResponder
tests/orchestration/tools/test_substrate_tools_comprehension_real_model.py:18:from substrate.tools.tool import Tool
tests/orchestration/tools/test_substrate_tools_comprehension_real_model.py:288:    from substrate.tools.record_tools import make_inspect_record
tests/orchestration/turns/test_turn_moments.py:14:from substrate.models.deterministic_responder import DeterministicResponder
tests/orchestration/turns/test_turn_moments.py:15:from substrate.testing_support.responders import arespond_respond_to
tests/test_language_in_child_722.py:37:from substrate.cli.interpreter import own_interpreter_env
topologies/session/build_and_review_runs/build.py:28:from substrate.tools.background_tasks import TaskTable
topologies/session/build_and_review_runs/build.py:29:from substrate.tools.calculator import CALCULATOR
topologies/session/build_and_review_runs/build.py:30:from substrate.tools.suite import file_and_shell_suite
topologies/session/build_and_review_runs/build.py:31:from substrate.tools.tool import Tool, ToolContext
topologies/session/build_and_review_runs/review.py:24:from substrate.tools.background_tasks import TaskTable
topologies/session/build_and_review_runs/review.py:25:from substrate.tools.suite import file_and_shell_suite
topologies/session/build_and_review_runs/review.py:26:from substrate.tools.tool import Tool, ToolContext
topologies/session/build_and_review_runs/run_table.py:30:from substrate.topologies.tool_loop.events import ToolCall
topologies/session/build_and_review_runs/run_table.py:31:from substrate.tools.tool import ToolContext
topologies/session/build_and_review_runs/run_tool.py:12:from substrate.tools.tool import Tool, ToolContext
topologies/session/build_and_review_runs/start.py:13:from substrate.tools.background_tasks import TaskTable
topologies/session/build_and_review_runs/start.py:14:from substrate.tools.tool import ToolContext
topologies/session/child_session_delegation/delegate_tool.py:33:from substrate.tools.tool import Tool, ToolContext
topologies/session/events.py:12:from substrate.topologies.tool_loop.events import FinalAnswer, ToolProgress
topologies/session/model_drivers/context_window.py:31:from substrate.models.deterministic_responder import DeterministicResponder
topologies/session/model_drivers/context_window.py:32:from substrate.models.exceptions import ContextLengthUnknownError, IntrospectionUnavailableError
topologies/session/model_drivers/context_window.py:33:from substrate.models.model_call import Responder
topologies/session/model_drivers/context_window.py:34:from substrate.models.model_capabilities import CommandMetadata, ModelIntrospection
topologies/session/model_drivers/mcp_channel.py:28:from substrate.tools.tool import Tool
topologies/session/model_drivers/mcp_channel.py:29:from substrate.tools.tool_arguments import ollama_tools
topologies/session/model_drivers/ollama_probe.py:13:from substrate.models.ollama.connection import ollama_base_url
topologies/session/model_drivers/responders.py:14:from substrate.models.command_line.responder import CommandLineResponder
topologies/session/model_drivers/responders.py:15:from substrate.models.deterministic_responder import DeterministicResponder
topologies/session/model_drivers/responders.py:16:from substrate.models.ollama.responder import OllamaResponder
topologies/session/model_drivers/response_execution.py:19:from substrate.models.command_line.stream_parsers import (
topologies/session/model_drivers/response_execution.py:27:from substrate.models.model_call import ModelRequest, ModelUsage, joined_prompt
topologies/session/model_drivers/response_execution.py:28:from substrate.models.model_capabilities import (
topologies/session/model_drivers/response_execution.py:34:from substrate.topologies.tool_loop.events import ToolCall, ToolCallOrigin
topologies/session/model_drivers/response_execution.py:35:from substrate.tools.tool import Tool
topologies/session/model_drivers/response_execution.py:36:from substrate.tools.tool_arguments import named_to_positional, ollama_tools, parse_tool_call
topologies/session/model_drivers/roster.py:11:from substrate.models.ollama.connection import ollama_base_url
topologies/session/predicates.py:11:from substrate.topologies.tool_loop.events import ToolCallOrigin
topologies/session/producers/lifecycle.py:12:from substrate.models.model_capabilities import CommandMetadata
topologies/session/producers/lifecycle.py:13:from substrate.topologies.tool_loop.events import ToolCallOrigin, ToolResult
topologies/session/producers/lifecycle.py:14:from substrate.topologies.tool_loop.tool_runner import tool_runner
topologies/session/producers/model_step.py:16:from substrate.models.model_call import ModelRequest, ModelUsage, Responder
topologies/session/producers/model_step.py:17:from substrate.models.model_capabilities import (
topologies/session/producers/model_step.py:20:from substrate.models.token_count import count_tokens
topologies/session/producers/model_step.py:21:from substrate.topologies.tool_loop.events import ToolCall
topologies/session/producers/model_step.py:22:from substrate.tools.tool import Tool
topologies/session/producers/model_step.py:23:from substrate.tools.tool_arguments import describe_suite
topologies/session/producers/registrations.py:10:from substrate.models.deterministic_responder import DeterministicResponder
topologies/session/producers/registrations.py:11:from substrate.models.token_count import count_tokens
topologies/session/producers/registrations.py:12:from substrate.topologies.tool_loop.events import ToolCall, ToolResult
topologies/session/prompt_assembly/fragments.py:18:from substrate.tools.tool import Tool
topologies/session/prompt_assembly/fragments.py:19:from substrate.tools.tool_arguments import describe_suite
topologies/session/prompt_assembly/history_window.py:16:from substrate.models.token_count import count_tokens
topologies/session/prompt_assembly/model_prompt.py:16:from substrate.topologies.tool_loop.events import FinalAnswer, ToolCall, ToolResult
topologies/session/prompt_assembly/model_skills/skills.py:31:from substrate.tools.tool import Tool, ToolContext
topologies/session/prompt_assembly/notices.py:13:from substrate.tools.background_tasks import TaskStatus
topologies/session/prompt_assembly/session_prompt_producer.py:25:from substrate.tools.tool import Tool
topologies/session/session_management/background_work.py:17:from substrate.tools.background_tasks import TaskTable
topologies/session/session_management/session_creation/from_manifest.py:17:from substrate.tools.background_tasks import TaskTable
topologies/session/session_records/context_slice.py:13:from substrate.topologies.tool_loop.events import FinalAnswer
topologies/session/session_records/handoff_measure.py:11:from substrate.topologies.tool_loop.events import ToolCall
topologies/session/session_records/session_record.py:16:from substrate.topologies.tool_loop.events import FinalAnswer
topologies/session/session_tools/assembly.py:12:from substrate.tools.background_tasks import TaskTable
topologies/session/session_tools/assembly.py:13:from substrate.tools.calculator import CALCULATOR
topologies/session/session_tools/assembly.py:14:from substrate.tools.record_tools import make_inspect_record
topologies/session/session_tools/assembly.py:15:from substrate.tools.suite import file_and_shell_suite
topologies/session/session_tools/assembly.py:16:from substrate.tools.tool import (
topologies/session/session_tools/listings.py:14:from substrate.tools.tool import Tool, ToolContext, positive_integer
topologies/session/session_tools/run_topology.py:15:from substrate.tools.tool import Tool, ToolContext, require_argument
topologies/session/topology_configuration.py:19:    from substrate.models.model_call import Responder
topologies/session/topology_configuration.py:22:    from substrate.tools.background_tasks import TaskTable
topologies/session/topology_configuration.py:23:    from substrate.tools.tool import Tool
topologies/session/triggers/factories.py:19:from substrate.topologies.tool_loop.events import ToolCall, ToolResult
topologies/session/triggers/inputs.py:13:from substrate.models.command_line.stream_parsers import CLAUDE_STREAM_JSON
topologies/session/triggers/inputs.py:14:from substrate.models.model_capabilities import StreamingResponder, ToolCallingResponder
topologies/session/triggers/inputs.py:15:from substrate.models.token_count import CLAUDE_FACTOR, count_tokens
topologies/session/triggers/inputs.py:16:from substrate.tools.tool_arguments import ollama_tools
topologies/session/views/projections.py:29:from substrate.topologies.tool_loop.events import ToolResult
topologies/session/views/turn_state.py:18:from substrate.topologies.tool_loop.events import ToolResult
```

### S2

```
launch/builders.py:12:from examples.best_of_n_verified import BestOfNVerified, verify_by_model
launch/builders.py:13:from examples.fanout_review import FanoutReview, ReviewSubject
launch/builders.py:14:from examples.fanout_review.command_line import DEFAULT_COMMIT, changed_files
launch/builders.py:15:from examples.prompts import prompt_environment
launch/builders.py:16:from examples.research_sweep import Document, ResearchSweep
launch/builders.py:43:    prompts = prompt_environment("examples.best_of_n_verified")
launch/builders.py:68:        prompts=prompt_environment("examples.research_sweep"),
scripts/run_best_of_n_verified.py:18:from examples.best_of_n_verified import BestOfNVerified, verify_by_model  # noqa: E402
scripts/run_best_of_n_verified.py:19:from examples.prompts import prompt_environment  # noqa: E402
scripts/run_best_of_n_verified.py:30:    prompts = prompt_environment("examples.best_of_n_verified")
scripts/run_fanout_review.py:20:from examples.fanout_review import FanoutReview, ReviewSubject  # noqa: E402
scripts/run_fanout_review.py:21:from examples.fanout_review.command_line import changed_files  # noqa: E402
scripts/run_research_sweep.py:18:from examples.prompts import prompt_environment  # noqa: E402
scripts/run_research_sweep.py:19:from examples.research_sweep import ResearchSweep  # noqa: E402
scripts/run_research_sweep.py:20:from examples.research_sweep.command_line import read_document  # noqa: E402
scripts/run_research_sweep.py:46:        prompts=prompt_environment("examples.research_sweep"),
tests/orchestration/applications/test_shipped_manifests.py:58:    from examples.fanout_review import FanoutReview
tests/orchestration/applications/test_shipped_manifests.py:72:    from examples.best_of_n_verified import BestOfNVerified
tests/orchestration/applications/test_shipped_manifests.py:84:    from examples.research_sweep import ResearchSweep
```

### S3

```
daemon/exchange.py:17:from session_errors import RECORD_TORN
daemon/exchange.py:19:from substrate_boundary import api
daemon/paths.py:10:from substrate_boundary import api
daemon/runs/routes_records.py:14:from substrate_boundary import api
daemon/runs/routes_records.py:32:    from substrate_boundary import read_meta, read_rows
daemon/runs/routes_records.py:59:    from substrate_boundary import read_report, report_path
daemon/sessions/lifecycle.py:10:from substrate_boundary import api
daemon/sessions/routes_agent.py:90:    from substrate_boundary import UserMessage as SessionUserMessage
daemon/sessions/routes_catalog.py:10:from substrate_boundary import Control
daemon/sessions/routes_edit.py:10:from substrate_boundary import Control, GuidanceLevel, api, guidance_bundle, guidance_level
daemon/sessions/routes_end.py:10:from session_errors import FRESH_SESSION_NEVER_OPENED, SESSION_ENDED_MID_TURN
daemon/sessions/routes_events.py:11:from substrate_boundary import api
daemon/sessions/routes_open.py:13:from substrate_boundary import Control, guidance_bundle, guidance_level
daemon/sessions/routes_open.py:72:        from substrate_boundary import resolve_role_prompt
daemon/sessions/routes_turn.py:12:from session_errors import SESSION_DELETED, SESSION_ENDED_MID_TURN
daemon/sessions/routes_turn.py:131:    from substrate_boundary import UserMessage as SessionUserMessage
daemon/sessions/routes_turn.py:146:            from substrate_boundary import prefix_context_slice
daemon/workspace/routes_write.py:15:from substrate_boundary import api
daemon/workspace/routes_write.py:127:    from substrate_boundary import FileWritten
demo_topologies.py:15:from substrate_boundary import (
gen_demo_records.py:32:from substrate_boundary import (
gen_demo_records.py:44:from substrate_boundary import TaskTable, Tool, file_and_shell_suite
harness/observation/scene.py:111:        from substrate_boundary import api
harness/observation/scenes_attachments.py:74:    from substrate_boundary import api
harness/shakeout/fixtures/write_session_shapes.py:27:from substrate_boundary import all_completed, api
harness/shakeout/fixtures/write_session_shapes.py:28:from substrate_boundary import (
harness/shakeout/prompt_after_change.py:21:from substrate_boundary import api
scripts/gen_kinds.py:40:    from substrate_boundary import api
scripts/gen_kinds.py:41:    from substrate_boundary import DeterministicResponder
scripts/gen_kinds.py:42:    from substrate_boundary import session_topology
scripts/gen_kinds.py:43:    from substrate_boundary import LEGACY_SESSION_KINDS, TURN_END_KINDS
scripts/gen_kinds.py:44:    from substrate_boundary import INJECTED_EVENT_KINDS
scripts/gen_kinds.py:46:    from substrate_boundary import RunSpec
scripts/gen_kinds.py:47:    from substrate_boundary import TOPOLOGY_RUN_STARTED
scripts/gen_kinds.py:71:    from substrate_boundary import FILE_WRITTEN
scripts/gen_kinds.py:114:    from substrate_boundary import SessionStatus
scripts/gen_kinds.py:115:    from substrate_boundary import TaskStatus
scripts/gen_kinds.py:138:    from substrate_boundary import LEVEL_BUNDLES
scripts/gen_kinds.py:139:    from substrate_boundary import (
scripts/gen_kinds.py:187:    from substrate_boundary import language_catalog, language_drift, language_settings
scripts/gen_kinds.py:188:    from substrate_boundary import LANGUAGE_INTENTS
scripts/read_trace.py:54:from substrate_boundary import read_record  # noqa: E402
server.py:36:from substrate_boundary import api
server.py:38:from substrate_boundary import release_python_home
server.py:55:from substrate_boundary import daemon_client as _substrate_daemon_client
session_errors.py:22:from substrate_boundary import (
tests/_reread.py:47:from substrate_boundary import api
tests/_serving.py:83:    from substrate_boundary import api
tests/_serving.py:93:    from substrate_boundary import PRODUCER_STARTED, api
tests/orchestration/drivers/test_cli_reasoning_argv.py:20:from substrate_boundary import ModelRequest
tests/orchestration/drivers/test_harness_driver_profiles.py:22:from substrate_boundary import api
tests/orchestration/drivers/test_harness_driver_profiles.py:23:from substrate_boundary import CommandLineResponder, ModelRequest
tests/orchestration/drivers/test_harness_driver_streams.py:14:from substrate_boundary import CommandLineResponder
tests/orchestration/drivers/test_ollama_reasoning_request.py:12:from substrate_boundary import ModelRequest
tests/orchestration/session/test_kind_names.py:15:from substrate_boundary import DeterministicResponder, RunSpec, session_topology
tests/orchestration/stopping/test_runs_in_their_windows.py:31:from substrate_boundary import Initial, Producer, Topology, quiescence
tests/test_api_record_projection.py:29:from substrate_boundary import (  # noqa: E402
tests/test_assay_report_route.py:15:from substrate_boundary import ReportFile, report_path, write_report
tests/test_attachment_images_460.py:19:from substrate_boundary import read_record
tests/test_cli_driver_workspace_114.py:17:from substrate_boundary import api
tests/test_continue_from_494.py:22:from substrate_boundary import read_record
tests/test_daemon_uses_standard_121.py:13:from substrate_boundary import api
tests/test_daemon_uses_standard_121.py:14:from substrate_boundary import DeterministicResponder
tests/test_damage_inside_a_record.py:28:from session_errors import RECORD_TORN
tests/test_dellm_slash_122.py:13:from substrate_boundary import api
tests/test_driver_slash_pass_through_123.py:13:from substrate_boundary import ModelRequest, ModelResponse, ModelUsage, api
tests/test_end_interrupts_running_turn_107.py:23:from substrate_boundary import api  # noqa: E402
tests/test_end_interrupts_running_turn_107.py:24:from substrate_boundary import DeterministicResponder  # noqa: E402
tests/test_end_interrupts_running_turn_107.py:27:from substrate_boundary import UserMessage, session_topology  # noqa: E402
tests/test_esc_while_a_long_session_loads.py:27:from substrate_boundary import read_record
tests/test_file_routes_write.py:20:from substrate_boundary import read_record
tests/test_file_written_route.py:25:from substrate_boundary import read_record
tests/test_installed_substrate_boundary.py:70:    import substrate_boundary as ui
tests/test_language_shift_route_172.py:18:from substrate_boundary import ModelRequest, ModelResponse, ModelUsage
tests/test_model_class_278_daemon.py:14:from substrate_boundary import api
tests/test_old_tilde_workspace_159.py:16:from substrate_boundary import api
tests/test_old_tilde_workspace_159.py:17:from substrate_boundary import ModelRequest
tests/test_quit_clocks_519.py:23:from substrate_boundary import DeterministicResponder
tests/test_quit_clocks_519.py:25:from substrate_boundary import UserMessage, session_topology
tests/test_quit_queued_turn_699.py:24:from substrate_boundary import DeterministicResponder
tests/test_quit_queued_turn_699.py:28:from substrate_boundary import UserMessage, read_record, session_topology
tests/test_reread_language_characterization.py:15:from substrate_boundary import language_view
tests/test_server.py:21:from substrate_boundary import api  # noqa: E402
tests/test_server.py:255:    from substrate_boundary import workspace
tests/test_server_agent_compat.py:20:from substrate_boundary import api  # noqa: E402
tests/test_server_composition_111.py:22:from substrate_boundary import api
tests/test_server_composition_111.py:23:from substrate_boundary import daemon_client
tests/test_server_daemon_shutdown.py:33:from substrate_boundary import api  # noqa: E402
tests/test_server_daemon_shutdown.py:34:from substrate_boundary import assert_event  # noqa: E402
tests/test_server_piece_b_review_folds.py:23:from session_errors import SESSION_DELETED  # noqa: E402
tests/test_server_piece_b_review_folds.py:96:        from substrate_boundary import DeterministicResponder
tests/test_server_piece_b_review_folds.py:133:    from substrate_boundary import api as substrate_api
tests/test_server_piece_b_review_folds.py:146:    from substrate_boundary import api as substrate_api
tests/test_server_security_boundary_110.py:138:    from substrate_boundary import workspace
tests/test_server_session_410_after_end.py:21:from session_errors import SESSION_DELETED  # noqa: E402
tests/test_server_session_delete.py:26:from substrate_boundary import api  # noqa: E402
tests/test_server_session_delete.py:29:from session_errors import SESSION_DELETED  # noqa: E402
tests/test_server_session_end.py:28:from substrate_boundary import api  # noqa: E402
tests/test_server_session_end.py:29:from substrate_boundary import assert_event  # noqa: E402
tests/test_server_session_interrupt.py:31:from substrate_boundary import api  # noqa: E402
tests/test_server_session_interrupt.py:32:from substrate_boundary import PRODUCER_CANCELLED, PRODUCER_STARTED  # noqa: E402
tests/test_server_session_interrupt.py:33:from substrate_boundary import PerEvent, any_of, pause_await_input, quiescence  # noqa: E402
tests/test_server_session_interrupt.py:34:from substrate_boundary import (  # noqa: E402
tests/test_server_session_interrupt.py:52:    from substrate_boundary import Park  # noqa: E402
tests/test_server_session_patch.py:144:    from substrate_boundary import DeterministicResponder
tests/test_server_session_patch_guidance_161.py:14:from substrate_boundary import guidance_bundle, guidance_level
tests/test_server_session_patch_per_turn.py:95:    from substrate_boundary import api
tests/test_server_session_sse.py:29:from substrate_boundary import assert_event, assert_no_event  # noqa: E402
tests/test_server_session_sse.py:131:    from substrate_boundary import api as substrate_api
tests/test_server_session_turn.py:29:from substrate_boundary import api  # noqa: E402
tests/test_server_session_turn.py:31:from substrate_boundary import assert_event  # noqa: E402
tests/test_server_session_turn_context.py:18:from substrate_boundary import api  # noqa: E402
tests/test_server_sigterm_109.py:22:from substrate_boundary import api
tests/test_server_topology_run_225a.py:25:from substrate_boundary import (  # noqa: E402
tests/test_session_composite_cascade_end_225b.py:18:from substrate_boundary import api  # noqa: E402
tests/test_session_registry_boot_scan_preserves_ended.py:72:    from substrate_boundary import RecordGapError
tests/test_session_registry_first_turn_uses_run.py:34:from substrate_boundary import api  # noqa: E402
tests/test_session_registry_first_turn_uses_run.py:39:from substrate_boundary import SessionEndRequested, UserMessage  # noqa: E402
tests/test_shutdown_interrupts_running_turn_101.py:21:from substrate_boundary import api  # noqa: E402
tests/test_shutdown_interrupts_running_turn_101.py:22:from substrate_boundary import DeterministicResponder  # noqa: E402
tests/test_shutdown_interrupts_running_turn_101.py:25:from substrate_boundary import UserMessage, session_topology  # noqa: E402
tests/test_turn_attachments_388.py:25:from substrate_boundary import read_record
tests/test_turn_attachments_446.py:20:from substrate_boundary import read_record
tests/test_turn_attachments_453.py:17:from substrate_boundary import read_record
tests/test_workspace_temp_paths_093c.py:18:from substrate_boundary import api  # noqa: E402
tests/test_workspace_write_387.py:24:from substrate_boundary import read_record
```
