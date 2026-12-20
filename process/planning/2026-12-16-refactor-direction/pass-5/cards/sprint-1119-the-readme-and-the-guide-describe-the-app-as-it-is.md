---
id: 1119
status: pending
phase: 5
pass_kind: docs
---

# Sprint 1119 — the README and the guide describe the app as it is

*Committed in substrate-ui.*

## scope

`README.md`, `.githooks/README.md` and `docs/architecture/session-and-substrate.md` name the files, the hooks and the packages that are there after this pass. Every path they give exists.

## prerequisites

- 601, 602, 691, 692, 821–823, 851 (change lines of the three documents)
- 411, 420 (the example topologies come from the installed package, and the contract that keeps them out of `topologies/`)
- 443, 451–453 (the input Producer, the report as a topology, `configuration.py`, `topology.py`)
- 902 (the index of gates is in its parts)
- 1114 (the list has 22 hooks)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `README.md`, `.githooks/README.md`, `docs/architecture/session-and-substrate.md`
- `.pre-commit-config.yaml`, `.githooks/pre-commit`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No command a person is told to run changes what it does.
- The licensing text, the boundary, the description of the window and the text on the visibility of tests stay word for word.

## artifact contract

### Files created

- none

### Files modified

- `README.md`
- `.githooks/README.md`
- `docs/architecture/session-and-substrate.md`

### Edits

A line named by its first words is replaced whole; no other line of its document begins so.

1. **`README.md`**. Under "Architecture", the line that begins ``| `topologies/session/` |``:

```
| `topologies/session/` | The session topology, `SessionTopology`, with its turns, child sessions, language analysis, records and workspace, built from the parts of the installed Substrate library. |
```

The line that begins ``| `src/renderer/index.html` ``:

```
| `src/renderer/index.html`, `src/renderer/main.tsx`, `src/renderer/app/`, `src/renderer/window/`, `src/renderer/editor/` | The window: the page, the entry that mounts the React app, the app (`App.tsx`), its areas and the editor view. |
```

One new line, directly below that one:

```
| `src/window_host/`, `src/service_host/` | Two utility processes of Electron: one for each window, which carries its requests and streams to the backend, and one for the app, which reads, searches and writes workspace files. |
```

The line that begins ``| `harness/shakeout/*.ts` |``:

```
| `harness/shakeout/`, `harness/gates/` | Gates that drive the real window through Playwright's `_electron.launch`. `harness/gate_index.ts` puts the list of every gate together. |
```

The line that begins ``| `tests/*.py` |``:

```
| `tests/` | pytest: one folder for each of `backend/`, `command_line/`, `topologies/`, `harness/` and `scripts/`. |
```

The paragraph that begins `Substrate is a non-editable local dependency` and ends `and the local package workflow.`:

```
Substrate is a non-editable local dependency in this repository's own `.venv`; refresh it after
library edits with `scripts/release/install-local-substrate.sh`. The app uses its public names, and
the packages installed with it: `substrate_tools`, `substrate_language_models`, `substrate_assays`
and `example_topologies`. Language analysis belongs here, under
`topologies/session/language_analysis/text_measurement/`. The contracts of `.importlinter` and
`tests/test_substrate_import_boundary.py` hold that direction.
[Session and Substrate](docs/architecture/session-and-substrate.md) names every layer, the
topology's files, and the local package workflow.
```

2. **`.githooks/README.md`**. From the line that begins `` `pre-commit` runs `` to the line that begins ``7. `gen-kinds` ``:

```
`pre-commit` wraps and formats the staged Python and TypeScript files with `../substrate/scripts/format_staged.sh`, and then runs `uvx pre-commit@4.7.0 run` on what is staged. The checks and their order are the list in `.pre-commit-config.yaml`, and each entry there says what it checks. The runbook at the root of the repository has a table of them, with the command and the baseline of each, in its chapter "Checks".
```

3. **`docs/architecture/session-and-substrate.md`**. Old:

```
need the UI repository to run a topology, inspect a record, or use its preserved examples.
```

New:

```
need the UI repository to run a topology, inspect a record, or use its example topologies.
```

The line that begins `| Public Python computation library |`:

```
| Public Python computation library | The parts, the Topology that arranges them and holds its Bus, and the durable run record, in the package `substrate`; its tools, model adapters and example topologies in packages beside it |
```

The line that begins `| Product Python topology |`:

```
| Product Python topology | `SessionTopology`, a named class composed of the library's parts, with its mechanisms, in `topologies/session/` |
```

The line that begins `| HTTP transport |`:

```
| HTTP transport | `server.py` starts the server; `backend/` holds the listeners, the routes, the trace and the quit |
```

The line that begins `| Command interface |`:

```
| Command interface | `command_line/` holds the verbs of `python -m command_line` and their client of the server |
```

The line that begins `| Electron TypeScript |`:

```
| Electron TypeScript | `src/main/index.ts` starts the app; `src/main/` holds the main process; `src/preload/index.ts` is the bridge to the window; `src/window_host/` and `src/service_host/` are the two utility processes; `src/shared/` holds what several processes read |
```

The line that begins `| Renderer TypeScript/React |`:

```
| Renderer TypeScript/React | `src/renderer/main.tsx` starts the window and mounts the app; `src/renderer/app/` composes it; `src/renderer/controller/` coordinates panes; `src/renderer/window/`, `src/renderer/views/` and `src/renderer/editor/` draw it |
```

The table under "The topology is visible in its files", from the line that begins ``| `definition.py` |`` to the line that begins ``| `config.py` |``:

```
| `topology.py` | `SessionTopology(Topology)`: its constructor builds the parts and hands them to `Topology` |
| `configuration.py` | `SessionConfig`, what that constructor takes |
| `events.py` | The session's events and the fields of each |
| `producers/` | The Producers, put together in `registrations.py` |
| `session_inputs/input_producer.py` | `SESSION_INPUT`, the Producer of every event that comes from outside a run |
| `views/` | The Views, in `projections.py`, and the state of a turn, in `turn_state.py` |
| `predicates.py` | The Predicates several Triggers ask |
| `triggers/` | The Triggers, in `factories.py`, and the input each one hands on, in `inputs.py` |
| `termination.py` | When a run pauses and ends, and the refusal of a policy the session cannot have |
| `build_and_review_runs/report_topology.py` | `ReportTopology`, which a build or a review includes |
```

The two paragraphs below it, from `This is composition with a library.` to `same run/resume execution machinery as a public topology.`:

```
This is composition with a library. `producers/registrations.py` imports `Producer` from
`substrate` and makes the session's Producers with it, and `topology.py` subclasses `Topology` as
a small example does. Only the topology is subclassed; every part is an instance. A small example
can put these roles in one file. The session keeps them apart so that a larger program can be read.

The Topology makes its Bus from its other parts. `turn_execution/runtime_setup.py` makes the
`Runtime` of a run, with a record kept on disk and 50,000 microseconds for a Predicate. The thread
of a turn holds that `Runtime` while the run goes on, because an interrupt and the quit reach the
run through it.
```

The paragraph that begins `` `language/analysis/` owns ``, in its first two sentences. Old:

```
`language/analysis/` owns the algorithms, lexicons and reference data. The surrounding
`language/` modules integrate analysis with the session and its child process, settings,
producer and view.
```

New:

```
`language_analysis/text_measurement/` owns the algorithms, lexicons and reference data. The modules
of `language_analysis/` around it connect them with the session: its child process, settings,
Producer and view.
```

The paragraph that begins `The library owns the preserved example factories` and ends `core organization.`:

```
The example topologies are substrate's. They are installed with it, as `example_topologies`, and the
app holds no version of them. `backend/applications/` holds what a person starts them by: a manifest
for each application, the bundle of guidance some have, the function that builds each from the inputs
of a run, and the runs themselves. An import contract keeps `example_topologies` out of
`topologies/`.
```

### Content assertions

- Every path the three documents give is there. Paths of the table of the topology's files are read from `topologies/session/`:

```
uv run --project . python - <<'PY'
import re
from pathlib import Path

guide = Path("docs/architecture/session-and-substrate.md")
missing = []
for document in (Path("README.md"), Path(".githooks/README.md"), guide):
    for name in re.findall(r"`([\w./-]+)`", document.read_text()):
        if re.match(r"(src|backend|topologies|command_line|harness|tests|scripts|docs)/", name) and not Path(name).exists():
            missing.append(f"{document}: {name}")
table = guide.read_text().split("## The topology is visible in its files")[1].split("\n\nThis is composition")[0]
for name in re.findall(r"^\| `([\w./]+)` \|", table, re.M):
    if not (Path("topologies/session") / name).exists():
        missing.append(f"{guide}: {name}")
assert not missing, missing
PY
```

- Nothing of the old text is left: `sh -c '! grep -nE "reveal|preserved example|\`(definition|bus|producers|views|triggers|trigger_inputs|config)\.py\`|language/analysis|launch/|daemon/|seven .repo" README.md .githooks/README.md docs/architecture/session-and-substrate.md'`
- The licensing text did not change: `bash -c 'diff <(git show HEAD:README.md | sed -n "/^## Licensing and use/,\$p") <(sed -n "/^## Licensing and use/,\$p" README.md)'`

### Command exit codes

- `uv run --project . python scripts/checks/check_server_refs.py` returns 0

## observation contract

None; the card changes documents.

## rules

- 16: the list of hooks has one home, `.pre-commit-config.yaml`; the README of the hooks points to it and no longer repeats it.

## done criteria

A person who follows a path in one of the three documents finds what the document says is there.

## notes

`.githooks/README.md` listed seven hooks. The list has 22, and the README had fallen behind it.

**Read, and not changed.** `AGENTS.md` and `CLAUDE.md` name the vocabulary at the place card 821 gives them, and nothing else of them is out of date. `docs/language/` tells of work that has its date and of files of substrate from before the language analysis came to the app. `captures/README.md` describes captures of their day. `backend/applications/README.md` is card 608's.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Three documents, one concept.
