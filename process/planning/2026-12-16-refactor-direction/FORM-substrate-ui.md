# Form of substrate-ui

*Where everything in substrate-ui goes, under the rules of `standards/python-form.md` for its Python and the established Electron and React layout for its TypeScript. Written for pass 5. The structure test of substrate-ui reads the Python tree below, and the cards change the code to it. Paths are from the root of substrate-ui.*

## What it is

An Electron app with a server of its own. It has two sides, and the top of the repository shows them:

- `src/` is the app: the Electron processes and the React window. TypeScript.
- `backend/` is the server the app starts, and the session topology it runs. Python, one import package, `backend`.

**Nothing the app does today is lost.** Every route, command, tool and application works after the pass as before it. Code moves and takes its right form; a thing goes only when nothing reaches it.

Beside them stand `tests/`, `harness/`, `scripts/`, `build/`, `docs/`, `process/` and the tools' settings. Nothing else.

## The app

The layout is the one electron-vite looks for by default (electron-vite.org, "Getting Started" and "Building for Production"): `src/main/index.ts`, `src/preload/index.ts`, `src/renderer/index.html`. The build tool does not change.

```
src/
  main/               from electron/main.ts and electron/main/; index.ts is the entry and starts the app itself
  preload/
    index.ts          from electron/preload.ts
  renderer/           from web/
    index.html        from web/reveal.html
    main.tsx          from web/window/boot.ts; mounts App
    app/  controller/  display_settings/  editor/  instrumentation/  surface/
    transport/  views/  vocabulary/  window/  workspace/
  window_host/        from electron/window_host/, a utility process
  service_host/       from electron/service_host/, a utility process
  shared/             what more than one process reads: menu_commands.ts, signals.gen.ts, identity.json
```

- `electron/main/application.ts` is folded into `src/main/index.ts` and the modules it calls, so that the entry does something (comment 23).
- `main/daemon_process.ts` and `main/daemon_readiness.ts` are `main/backend_process.ts` and `main/backend_readiness.ts`.
- A spec stands in `__tests__/` beside what it tests, as today.
- `src/renderer/workspace/` and `src/renderer/display_settings/` hold one and two modules, and are folded into the folders that use them.

**Files over 500 lines** are cut by what each piece does (*Extract Class*, *Extract Function*; react.dev, "Thinking in React"): `App.tsx`, `service_host/files.ts`, `window_host/main.ts`, `service_host/search.ts`, `EditorArea.tsx`, `WorkspaceSearch.tsx`, `StudioPage.tsx`, `Dialogs.tsx`, `window_host/requests.ts`, `FileTree.tsx`. Generated files (`*.gen.ts`, `signals_gen.py`) and the harness's fixtures are not judged. `harness/file_service_parity.ts` and `harness/gate_index.ts` are cut too.

## The backend

```
backend/
  __init__.py
  __main__.py                 from server.py
  signals_gen.py
  server/                     from daemon/
    __init__.py
    app_state.py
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
      errors.py               from session_errors.py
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
      git.py
      listing.py
      read.py
      routes_read.py
      routes_search.py
      routes_write.py
      search.py
  applications/               from launch/; the applications a session's tools and the server's routes start
    __init__.py
    builders.py
    catalog.py
    one_shot_runs.py
    pair_coding.py
    manifests/
  command_line/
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
    handoff.py
    language.py
    session.py
    templates/                from src/substrate/examples/templates/
  topologies/
    __init__.py
    session/
      __init__.py
      configuration.py        from topology_configuration.py
      events.py
      predicates.py
      termination.py
      topology.py             from topology_definition.py; holds class SessionTopology
      build_and_review_runs/
      child_session_delegation/
      language_analysis/
      model_drivers/
      producers/
      prompt_assembly/
      session_inputs/
      session_management/
      session_records/
      session_tools/
      session_vocabulary/
      triggers/
      turn_execution/
      views/
      workspace_access/
```

The folders of `topologies/session/` keep their modules, but for these:

| Today | Becomes | Why |
| --- | --- | --- |
| `prompt_assembly/model_skills/skills.py` | `prompt_assembly/skills.py` | a folder of one module |
| `session_management/session_creation/` (2) | `session_management/claude_code_transcript.py`, `from_manifest.py` | a folder of two |
| `session_inputs/interrupt.py`, `append.py` | `session_inputs/input_producer.py` | outside input and interrupts come from one input Producer (the plan) |
| `build_and_review_runs/topology_fragment.py` | a Topology that the session includes | `Fragment` goes (the plan) |
| a driver, today a name string in `roster.py` and `cli_catalog.py` | `model_drivers/driver.py`, class `Driver` | comment 22 |

- **Events.** `events.py` declares every event of the session, `ToolCall`, `ToolResult`, `ToolProgress`, `FinalAnswer` and `ToolCallOrigin` among them.
- **Faces.** No `__init__.py` is empty. The face of `topologies/session/` names `SessionTopology`, its configuration and its events, so the entry point is the first thing a reader sees (comments 28 and 29).
- **`substrate_boundary.py` goes.** The import contract `public-names-only` already holds the app to substrate's public names. What the module gathers is imported from its own home.

## What goes

| Goes | Note |
| --- | --- |
| the folder `launch/` and its name | comments 24 and 25; its code is `backend/applications/`. `/api/applications`, `/api/runs/` and the session tools `run_topology`, `run_topology_poll`, `list_applications` and `list_topologies` work as before |
| `tools/globalthis_allowed.txt` | empty |
| the empty `per-turn.md` and `style.md` of the shipped bundles, and `scripts/baselines/entries/.gitkeep` | empty; the loader takes a missing file for an empty one |

**The topologies its applications run.** `best_of_n_verified`, `fanout_review` and `research_sweep` come into the app from `src/substrate/examples/`, with what they use of `best_of_n` and `code_review`, as `backend/topologies/<name>.py`. The app runs them, so they are its own, and it imports no example topology. The three `scripts/run_*.py` run them from there, in `scripts/development/`.

The bundles the app uses move from `src/substrate/examples/manifests/` to `topologies/session/prompt_assembly/guidance_bundles/shipped/`.

## Tests

`tests/` mirrors the two sides and the scripts (comment 27; rule 10):

```
tests/
  conftest.py
  backend/
    server/            one folder for each of backend/server/
    command_line/
    topologies/session/    one folder for each of its folders
  scripts/
  support/             the helpers now named tests/_*.py, and tests/orchestration/support/
  fixtures/
```

- A test goes to the folder of the module whose behavior it checks. A file is named for that behavior, and no name ends in a sprint's number.
- `demo_topologies.py` and `gen_demo_records.py` make records for tests, and go to `scripts/generate/`.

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

The contracts of `.importlinter` stand, with the new names. From the top: `backend.command_line` and `backend.__main__`; `backend.server`; `backend.applications`; `backend.topologies`; the packages of substrate. The layers inside `server/` and inside `topologies/session/` stay as they are written there. Two are added: nothing imports `example_topologies`, and nothing in `backend` imports `substrate_testing` or `substrate_command_line`, but for `substrate_command_line.interpreter`.

## What the app bundles

`scripts/release/sync-kernel.sh` puts substrate into the app as one wheel. It becomes one wheel for each package the app uses: `substrate-kernel`, `substrate-language-models`, `substrate-tools` and `substrate-command-line`. Each is checked by its hash, as the one is today.

## Errors, internal code, tooling

- The app's errors have no common base today. Each area keeps its own in its `exceptions.py` (rule 6).
- No internal subpackage. No module carries a leading underscore.
- The ruff codes of the standard, the structure test and the import contracts run in the commit hook and CI. A code the code still breaks is named in `per-file-ignores`, and the card that mends the last module of a folder takes it out.
- `backend/` has no consumer outside the repository. `harness/` and `electron-builder.config.js` name its files by path, and move with it.
