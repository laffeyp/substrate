# Form of substrate-ui

*Where everything in substrate-ui goes, under the rules of `standards/python-form.md` for its Python and the established Electron and React layout for its TypeScript. Written for pass 5; pass 6 adds the heading below. The structure test of substrate-ui reads the Python tree below, and the cards change the code to it. Paths are from the root of substrate-ui.*

## What it is

An Electron app with a server of its own. The top of the repository shows both sides:

- `src/` is the app: the Electron processes and the React window. TypeScript.
- `backend/` is the server the app starts, with `topologies/`, which holds the session topology it runs, and `command_line/`, the commands for a person at a terminal. Python.
- `server.py` is the script that starts the backend. It keeps its name and its place: the app, the user's own `config.toml`, the scripts and the harness start it by that path.

**Nothing the app does today is lost.** Every route, command, tool and application works after the pass as before it. Code moves and takes its right form; a thing goes only when nothing reaches it.

Beside them stand `tests/`, `harness/`, `scripts/`, `build/`, `docs/`, `process/`, `captures/`, `runs/`, `_deprecated/`, the project's documents and the tools' settings. The last three folders and the documents stay as they are.

## The app

The layout is the plan's: `src/main/index.ts`, `src/preload/index.ts`, `src/renderer/`. The build tool does not change, and the built files stay in `web/dist` and `dist-main`.

```
src/
  main/               from electron/main.ts and electron/main/, with identity.json; index.ts is the entry and starts the app itself
  preload/
    index.ts          from electron/preload.ts
  renderer/           from web/
    index.html        from web/reveal.html
    main.tsx          from web/window/boot.ts; mounts App
    app/  controller/  display_settings/  editor/  instrumentation/  surface/
    transport/  views/  vocabulary/  window/  workspace/
  window_host/        from electron/window_host/, a utility process
  service_host/       from electron/service_host/, a utility process
  shared/             what more than one process reads: menu_commands.ts, signals.gen.ts
  tsconfig.json       from electron/tsconfig.json: main, preload and the two hosts, built into dist-main
```

- `electron/main/application.ts` is folded into `src/main/index.ts` and the modules it calls, so that the entry does something (comment 23).
- `main/daemon_process.ts` and `main/daemon_readiness.ts` are `main/backend_process.ts` and `main/backend_readiness.ts`.
- The root `tsconfig.json` checks `src/renderer` and the specs. `scripts/tsconfig.json` stays in `scripts/` and takes in its folders.
- A spec stands in `__tests__/` beside what it tests, as today.

**Files over 500 lines** are cut by what each piece does (*Extract Class*, *Extract Function*; react.dev, "Thinking in React"): `App.tsx`, `service_host/files.ts`, `window_host/main.ts`, `service_host/search.ts`, `EditorArea.tsx`, `WorkspaceSearch.tsx`, `StudioPage.tsx`, `Dialogs.tsx`, `window_host/requests.ts`, `FileTree.tsx`. Generated files (`*.gen.ts`, `signals_gen.py`) and the harness's fixtures are not judged. `harness/file_service_parity.ts`, `harness/gate_index.ts` and `scripts/sync-kernel.sh` (557 lines) are cut too.

## The Python

```
server.py                     starts the backend
signals_gen.py                generated from the signal vocabulary
vulture_whitelist.py          read by vulture, beside the modules
backend/                      the server
  __init__.py
  app_state.py
  exceptions.py
  exchange.py
  handler.py
  listeners.py
  paths.py
  process.py
  text_forms.py
  trace.py
  waits.py
  application_services/
    __init__.py
    owners.py
    shutdown.py
  applications/               the example topologies and sessions a session's tools and the server's routes start
    __init__.py
    builders.py
    catalog.py
    exceptions.py
    one_shot_runs.py
    pair_coding.py
    README.md
    manifests/                the five *.manifest.toml and the four *.bundle folders
  drivers/
    __init__.py
    login.py
    routes.py
  runs/
    __init__.py
    routes_records.py
    routes_topology.py
  sessions/
    __init__.py
    language.py
    lifecycle.py
    routes_agent.py
    routes_catalog.py
    routes_edit.py
    routes_end.py
    routes_events.py
    routes_open.py
    routes_turn.py
    routes_work.py
  workspace/
    __init__.py
    exceptions.py
    git.py
    listing.py
    read.py
    routes_read.py
    routes_search.py
    routes_write.py
    search.py
command_line/                 `python -m command_line <verb>`
  __init__.py
  __main__.py
  builder.py
  bundle.py
  chat.py
  chat_stream.py
  configuration.py
  console.py
  daemon.py
  daemon_client.py
  exceptions.py
  handoff.py
  language.py
  session.py
topologies/
  __init__.py
  session/
    __init__.py
    configuration.py
    events.py
    exceptions.py
    predicates.py
    termination.py
    topology.py               class SessionTopology
    build_and_review_runs/
      __init__.py
      build.py
      report.py
      report_topology.py
      review.py
      run_specification.py
      run_table.py
      run_tool.py
      start.py
    child_session_delegation/
      __init__.py
      child_session.py
      delegate_tool.py
    language_analysis/
      __init__.py
      child_process.py
      exceptions.py
      lines.py
      producer.py
      settings.py
      view.py
      views_cache.py
      text_measurement/
        __init__.py
        drift.py
        lexicon.py
        measures.py
        profile.py
        relation.py
        text.py
        catalog/
          __init__.py
          form.py
          lexicon.py
          measure.py
          relation.py
    model_drivers/
      __init__.py
      cli_catalog.py
      cli_versions.py
      context_window.py
      driver.py
      mcp_channel.py
      model_class.py
      ollama_probe.py
      responders.py
      response_execution.py
      roster.py
    producers/
      __init__.py
      lifecycle.py
      model_step.py
      registrations.py
    prompt_assembly/
      __init__.py
      baseline.py
      continued_session.py
      fragments.py
      history_window.py
      interrupt_fragment.py
      model_prompt.py
      notices.py
      resource_names.py
      roles.py
      session_prompt_producer.py
      guidance_bundles/
        __init__.py
        bundles.py
        exceptions.py
        guidance_level.py
        template.py
      model_skills/
        __init__.py
        skills.py
    session_inputs/
      __init__.py
      append.py
      attachments.py
      cancel_wait.py
      input_producer.py
      interrupt.py
    session_management/
      __init__.py
      background_work.py
      ending.py
      program_dependencies.py
      removal.py
      sessions.py
      state_folders.py
      session_catalog/
        __init__.py
        catalog.py
        end_callbacks.py
        exceptions.py
        manifest.py
        manifest_edits.py
        manifest_file.py
        name_index.py
        record_status.py
        status_buckets.py
      session_creation/
        __init__.py
        claude_code_transcript.py
        from_manifest.py
    session_records/
      __init__.py
      catalog.py
      context_slice.py
      current_record.py
      damage.py
      handoff_measure.py
      record_tail.py
      session_record.py
      views.py
      run_lineage/
        __init__.py
        parent_links.py
        run_record.py
        run_sequence.py
    session_tools/
      __init__.py
      assembly.py
      listings.py
      run_topology.py
    session_vocabulary/
      __init__.py
      controls.py
      kinds.py
      prompt_sources.py
    triggers/
      __init__.py
      ending_message.py
      factories.py
      inputs.py
    turn_execution/
      __init__.py
      dispatcher.py
      exceptions.py
      handles.py
      queue.py
      runtime_setup.py
      threads.py
    views/
      __init__.py
      projections.py
      turn_state.py
    workspace_access/
      __init__.py
      exceptions.py
      folder.py
      git_rules.py
      recent_workspaces.py
```

`tests/test_structure.py` of substrate-ui reads this block: every Python module of the app, by name. A folder that holds data alone, such as `shipped/` or `manifests/`, is not compared. The card that adds, renames or removes a module changes its line here.

`backend/` is the former `daemon/`, and `backend/applications/` the former `launch/`. In `topologies/session/`, `configuration.py` was `topology_configuration.py` and `topology.py` was `topology_definition.py`.

| Today | Becomes | Why |
| --- | --- | --- |
| `build_and_review_runs/topology_fragment.py` | `build_and_review_runs/report_topology.py`, class `ReportTopology(Topology)`, which the session includes | `Fragment` goes (the plan). The prompt fragments are events of the session and stay |
| a driver, today a name string and a dict of 15 keys in `cli_catalog.py` | `model_drivers/driver.py`: the frozen Structs `Driver`, with its name and those 15 keys as typed fields, `ModelFamily` and `ModelPin`, which its `versions` hold. `cli_catalog.py` keeps `KNOWN_CLI_ADAPTERS`, now `dict[str, Driver]`; `roster.py` and the routes in `backend/drivers/` read it | comment 22 |
| `session_errors.py` | `RECORD_TORN` in `backend/exchange.py`; `SESSION_DELETED`, `SESSION_ENDED_MID_TURN` and `FRESH_SESSION_NEVER_OPENED` in `backend/sessions/lifecycle.py`, because several route modules answer with them. `SESSION_ENDED_MID_DELEGATE` stays in `delegate_tool.py`, its home | a constant is in the module it configures (rule 7) |
| `substrate_boundary.py` | gone; each name is imported from its own home | every substrate name it gathers is public |
| `demo_topologies.py`, `gen_demo_records.py` | `scripts/generate/` | they make records for tests |

**Input from outside.** One input Producer, `SESSION_INPUT` in `session_inputs/input_producer.py`, recorded as `SessionProducerKind.SESSION_INPUT`, `"session_input"`, emits every event that comes from outside a run: `UserMessage`, `SessionEndRequested`, `InterruptRequested`, `FileWritten` and `TopologyRunStarted`. `SESSION_EXTERNAL` goes. `append.py`, `interrupt.py`, `dispatcher.py` and `run_table.py` keep what they do, and each hands its event to that Producer:

| Case | Today | After |
| --- | --- | --- |
| a message that begins a later turn | `Runtime.resume(resume_event=…)` | `Runtime.resume_with(topology, Initial(SESSION_INPUT, event))` |
| an event for a run that is live | `Runtime.inject_event(event)` | `Runtime.start_producer(Initial(SESSION_INPUT, event))` |
| an event for a record with no run, such as a file saved in the editor | `append_at_rest(root, event)` | `append_input(root, Initial(SESSION_INPUT, event))`; its refusals, the seq it returns, and the waits and locks of `append.py` stay |

Two things follow from an event that has a Producer:

- **A Trigger asks whose end it answers.** `skill_on_prompt_trigger`, `model_on_prompt_trigger`, `model_on_skill_trigger` and `return_on_language_trigger` answer the end of any Producer today. Each also asks `producer_kind_of(c)`: the session prompt for the first two, the skill fragment, and the language Producer. Otherwise the end of `SESSION_INPUT` starts the model a second time.
- **`append.py` says `live` when the event is on the record, and not before.** `start_producer` puts a start in the queue, and the run can pause before the event comes. `append.py` waits for the event of the instance it started; if the turn ends without it, it writes at rest. One call still writes the event once or not at all.

**Interrupts stop what they stop today.** A hard interrupt cancels the live model, or else the live tool; a soft one cancels the model, and during a tool only records `InterruptRequested`, through `SESSION_INPUT`. The child named by `record_root`, the interrupt that arrives before the loop is up, the time limit, the quit and the runs of `one_shot_runs.py` all stay. The cancel itself stays `Runtime.cancel_producer`, which ends one Producer; the policy's cancel-others would end every one but the sender.

- **Events.** `events.py` declares every event of the session, `ToolCall`, `ToolResult`, `ToolProgress`, `FinalAnswer` and `ToolCallOrigin` among them, with the names and fields they have, so that old records read. The session's `tool` Producer yields `ToolProgress` itself, as the tool loop's does. `scripts/gen_kinds.py` no longer adds `INJECTED_EVENT_KINDS`, `FILE_WRITTEN` and `TOPOLOGY_RUN_STARTED`, which Producers now declare; it still adds the kinds of old records.
- **The baseline.** `session_records/views.py` reads it from `SessionStarted`, and from `RunStarted` in a record whose `SessionStarted` has none, so the Structure page keeps its rows.
- **Faces.** No `__init__.py` is empty. The face of `topologies/session/` names `SessionTopology`, its configuration and its events (comments 28 and 29). A folder whose modules stand in more than one layer of the contract `session-layers` is a collection: its `__all__` lists its modules and it imports none (rule 5), because a full face there makes the imports circular. `tests/orchestration/test_modules_import_alone.py` proves each one. The line of `WORKING_AGREEMENT.md` that asks for empty files goes.

## What pass 6 changes

No folder of this tree moves. Pass 6 is a substrate pass: the fourteen deprecated modules and the old public names go in `substrate` only. The app already calls `append_input`, `Runtime.resume_with`, and `Runtime.start_producer` for outside events (`FORM-substrate-ui.md`, "Input from outside"). It still calls `Runtime.run` on a `Runtime` it holds to reach a live first run (`dispatcher.py`, `run_table.py`, `one_shot_runs.py`; `pass-6/T0.md`). No card of pass 6 changes substrate-ui production code unless a parallel substrate change forces an import path update; none is listed in `pass-6/CHUNKS.md` for pass 6. `process/` and `_deprecated/` are history.

## What goes

| Goes | Note |
| --- | --- |
| the folder `launch/` and its name | comments 24 and 25; its code is `backend/applications/`. The routes `/api/applications`, `/api/topology/<name>/run`, `/api/topology/<name>/status` and `/api/runs/clear`, and the session tools `run_topology`, `run_topology_poll`, `list_applications` and `list_topologies` work as before |
| `tools/globalthis_allowed.txt` | empty |
| the empty `per-turn.md` and `style.md` of the shipped bundles, and `scripts/baselines/entries/.gitkeep` | empty; the loader takes a missing file for an empty one |

**The example topologies a session can start.** `best_of_n_verified`, `fanout_review` and `research_sweep` are example topologies of substrate. The app holds no version of them: it imports the ones substrate installs, as the three `scripts/run_*.py` do, in `scripts/development/`.

Their manifests and bundles are in `manifests/`, with the app's own, since 2026-12-19.

## Tests

`tests/` mirrors the two sides and the scripts (comment 27; rule 10):

```
tests/
  conftest.py          and the conftest.py of a folder that has fixtures of its own
  backend/             one folder for each folder of backend/, applications/ among them
  command_line/
  topologies/session/  one folder for each of its folders
  harness/             the tests of harness/ and process/
  scripts/
  support/             the helpers now named tests/_*.py, and tests/orchestration/support/
  fixtures/
```

- A test goes to the folder of the module whose behavior it checks. A file is named for that behavior, and no name ends in a sprint's number.

## Scripts

One folder for each purpose (comment 26; CPython's `Tools/`):

| Folder | Holds |
| --- | --- |
| `scripts/checks/` | `check_*`, `fold_entries.py`, `source_files.py`, `smallest_test_set.ts`, `mutate_changed.sh`, `baselines/` and the two baselines beside it, `abbreviations.json` |
| `scripts/generate/` | `gen_*`, `build_syllables_cmudict.py`, `make_icon.py`, `render_design_frames.ts`, the demo records |
| `scripts/release/` | `release.sh`, `fetch-python-runtime.sh`, `install-local-substrate.sh`, `sync-kernel.sh` |
| `scripts/development/` | `read_trace.py`, `relaunch.sh`, `run_*` |
| `scripts/archive/` | finished studies: `assay_length_drift*`, `language_*`, `add_spdx_headers.py`, `check_layer_plan_rows.py`, `check_shape.py` |

## Layers

The contracts of `.importlinter` stand, with `daemon` renamed `backend` and `launch` renamed `backend.applications`, which is the lowest layer of `backend` and imports no other module of it. In `session-below-daemon`, `launch` leaves the sources, because that layer holds it now. `session_management/program_dependencies.py` names the types of `launch/` today; it declares Protocols with the methods it uses instead, so that `topologies` imports nothing of `backend`. Two contracts are added: nothing in `topologies/` imports `example_topologies`, and nothing in the app's Python imports `substrate_testing`, or `substrate_command_line` but for its `interpreter`.

**What a move takes with it.** The card that moves a folder changes in the same commit every file that names it by path:
- a path worked out from a file's own place: `daemon/paths.py`, `electron/main/install_identity.ts`, the `parent.parent` of the scripts, `tests/conftest.py`;
- the page the server answers at `/`;
- a package named in a string: `"launch"` in `catalog.py` and in `guidance_bundles/bundles.py`, which reads the bundles of `backend.applications` by that name, and `"examples.…"` in `builders.py` and the `run_*` scripts;
- the settings: `.pre-commit-config.yaml`, `.importlinter`, `.dependency-cruiser.cjs` and its known violations, `eslint.config.mjs` and its suppressions, `knip.jsonc`, `.jscpd.json`, `.nycrc.json`, `stryker.config.json`, `setup.cfg`, `.coveragerc`, `vite.config.ts`, the `tsconfig.json` files, `package.json`, `electron-builder.config.js`, `vulture_whitelist.py`, CI, and substrate's commit hook;
- the data of the checks: everything under `scripts/baselines/`, `dead_code_baseline.json`, `complexity_baseline.json`, `harness/library/product_imports.json`;
- the commands in `README.md`, the runbooks and `docs/`.

A check that finds none of its files fails, so that a move cannot leave one reading nothing.

## What the app bundles

One wheel, `substrate-kernel`, which `scripts/release/fetch-python-runtime.sh` builds and `sync-kernel.sh` checks. It holds each import package of substrate. The scripts that name `substrate` and `examples` one by one name every package of the wheel: the folders kept loose on disk, the import gate (which passes over `substrate_testing` but for its `conformance`, because the test helpers import pytest), the digests, the check for uncommitted changes in `release.sh` and `electron/main/build_commits.ts`, and `install-local-substrate.sh`.

## Errors, internal code, tooling

- The app's errors have no common base today. Each package keeps its own in its `exceptions.py` (rule 6), and a name that does not end in `Error` gains it (N818):

| Package | `exceptions.py` holds |
| --- | --- |
| `command_line/` | `DaemonNotRunningError`, `DaemonError` |
| `backend/` | `BodyTooLargeError`, `BadContentLengthError` |
| `backend/workspace/` | `SearchQueryError`, `WorkspaceConflictError` |
| `backend/applications/` | `ManifestError` |
| `topologies/session/` | the refusals, which the server and the tools both read: `UnknownApplicationError`, `SessionApplicationError`, `MissingInputError`, `NoBuilderError`, `BuilderFailedError`, `UnknownRunError`, `StoppingError`. `session_vocabulary/refusals.py` goes |
| `language_analysis/` | `ChildAbandonedError`, `ChildrenStoppedError`, `ChildDiedError` |
| `prompt_assembly/guidance_bundles/` | `BundleError` and its four, `TemplateError` |
| `session_management/session_catalog/` | `NameCollisionError` |
| `turn_execution/` | `SessionEndedMidTurnError`, `SessionBusyError`, `FreshSessionRequiresUserMessageError`, `TornRecordOnResumeError` |
| `workspace_access/` | `WorkspaceEscapeError` |

  A fault's text begins with the name of its class, as it does today, so the new name stands there, and the test that reads `"ChildDied: …"` reads the new one. No part of the app looks for a class by that text. Two contracts list every module: in `session-layers`, `exceptions` takes the layer of `session_vocabulary.refusals`; in `session-language-layers`, it stands beside `child_process`.
- No internal subpackage. No module carries a leading underscore.
- The ruff codes of the standard, the structure test and the import contracts run in the commit hook and CI. A code the code still breaks is named in `per-file-ignores`, and the card that mends the last module of a folder takes it out.
- The app's Python has no consumer outside the repository.
