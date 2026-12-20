---
id: 1118
status: pending
phase: 5
pass_kind: docs
---

# Sprint 1118 — the working agreement names what is there

*Committed in substrate-ui.*

## scope

In `WORKING_AGREEMENT.md` the project's identity, the policy on dependencies, the standing check, the commands and the last rows of the registry that were out of date name the files, folders, tools and counts of today. The edition from before this pass is kept in `process/archive/`.

## prerequisites

- 941 to 957 (leave the rows of the tests), 965, 969, 989, 995, 1006, 1012, 1015 (make the helpers), 986 (one goes)
- 1113, 1114, 1116, 1117
- every earlier card that changes `WORKING_AGREEMENT.md`

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`, hard rule 7
- `WORKING_AGREEMENT.md`
- `.pre-commit-config.yaml`, `.dependency-cruiser.cjs`, `audit-ci.jsonc`, `setup.cfg`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The rows that open with a date, the directions of the Architect, the tone canon's rules, the bridge mappings and the observation contract stay word for word.

## artifact contract

### Files created

- `process/archive/WORKING_AGREEMENT-2026-12-19-before-refactor-pass-5.md`

### Files modified

- `WORKING_AGREEMENT.md`

### Edits

Run from the root of the repository.

1. The edition the pass began with:

```
git show c8944615:WORKING_AGREEMENT.md > process/archive/WORKING_AGREEMENT-2026-12-19-before-refactor-pass-5.md
git add process/archive/WORKING_AGREEMENT-2026-12-19-before-refactor-pass-5.md
```

2. Each line below is one line of `WORKING_AGREEMENT.md`, named by its first words, which no other line has. It is replaced whole.

The line that begins `*Current as of 2026-12-14`:

```
*Current as of 2026-12-20, at the end of pass 5 of the refactor of 2026-12-16. Every earlier edition is in `process/archive/`, named for its date; the last is `WORKING_AGREEMENT-2026-12-19-before-refactor-pass-5.md`.*
```

The line that begins `- **Project type:**`:

```
- **Project type:** a macOS desktop app (Electron) over the Substrate runtime. A Python HTTP server (`server.py`, `backend/`) serves the sessions and records that `topologies/session/` runs and keeps, and starts the applications of `backend/applications/`. The window (`src/renderer/`) is React and TypeScript, built by Vite.
```

The line that begins `- **Primary languages:**`:

```
- **Primary languages:** Python 3.12+ (`server.py`, `backend/`, `topologies/`, `command_line/`, `scripts/`; stdlib `http.server`); TypeScript 5 (`src/`, `harness/`).
```

The line that begins `- **Relationship to substrate:**`:

```
- **Relationship to substrate:** a separate repo that depends on substrate as a library, by its public names only (contract `public-names-only` in `.importlinter`), and on the packages beside it: `substrate_tools`, `substrate_language_models`, `substrate_assays`, `example_topologies`, and of `substrate_command_line` its `interpreter` alone. The session topology lives here, in `topologies/session/`. `npm run pack:runtime` bundles one wheel with all of them into the app.
```

The line that begins `- **Commit-hook tooling:**`, in two of its phrases. Old:

```
its 21 hooks call this repository's checks
```

New:

```
its 22 hooks call this repository's checks
```

The line that begins `- **Import-graph rules, TypeScript`, in two of its phrases. Old:

```
(one rule, `no-circular`, severity `error`)
```

New:

```
(`no-circular`, and one rule for each edge between the parts of `src/` and `harness/` that is not allowed, all of severity `error`)
```

In the same line the sentence that begins `The four cycles standing on 2026-12-03 are in` and ends `read by `--ignore-known`.` becomes:

```
`.dependency-cruiser-known-violations.json` holds the edges of `src/renderer/app/App.tsx` into `src/renderer/window/` and no cycle; `npx depcruise-baseline src harness` writes it and `--ignore-known` reads it.
```

The line that begins `- **Dead-code detection, TypeScript`, in one phrase. Old:

```
`npm run knip` runs the tool alone and lists the 23 findings the baseline holds.
```

New:

```
`npm run knip` runs the tool alone and lists what the baseline holds.
```

The line that begins `- **Dependency audit with an allowlist`, in two phrases. Old:

```
except for the 18 tar advisory ids listed in `audit-ci.jsonc`
```

New:

```
except for the 21 tar advisory ids listed in `audit-ci.jsonc`
```

Old:

```
The 19th tar advisory, GHSA-p96f-8xj2-g85p,
```

New:

```
One more tar advisory, GHSA-p96f-8xj2-g85p,
```

Under "Tone canon", the line of the command that begins `grep -rEn`:

```
grep -rEn '\bagent\b|workflow|\bactor\b|\bspeaker\b' server.py backend src/renderer/index.html src/renderer/app src/renderer/window src/renderer/editor src/renderer/views src/renderer/surface src/renderer/controller \
```

The line that begins `- **Build:**`:

```
- **Build:** `npm run build` — tsc over `src/renderer/`, the harness's tsc, the tsc of main, the preload script and the two hosts into a cleared `dist-main/`, mypy on `server.py`, `backend/`, `topologies/` and `command_line/`, eslint, then Vite into `web/dist/`, which the server serves. Expected exit 0.
```

The line that begins `- **Commit hook**`:

```
- **Commit hook** (`.githooks/pre-commit`, via `core.hooksPath`): formats the staged files and runs the 22 hooks of `.pre-commit-config.yaml` through `uvx pre-commit@4.7.0 run`. They are `typecheck`, `signals`, `comments`, `status-literals` (substrate's script), `eslint`, `prettier`, `eslint-directive-reasons` (every `eslint-disable` comment gives its reason after `--`), `import-cycles` (`npm run cycles`), `ruff-check`, `ruff-format`, `import-layers` (`lint-imports`), `structure` (`tests/test_structure.py`: the Python modules are those of the form), `server-refs`, `gen-kinds`, `complexity-python`, `file-size`, `names`, `private-imports`, `gate-index`, `dead-code` (knip and vulture, each finding against `scripts/checks/dead_code_baseline.json`; fails on a new finding and on a stale entry), `shellcheck` and `gitleaks`. A check fails when a folder it reads holds no file.
```

The line that begins `The exact source/symbol destinations in`, the one paragraph under "Refactor follow-up canonical homes (2026-12-14)":

```
The registry above holds the home of every module. `process/planning/2026-12-14-refactor-followup/MOVES.tsv` records where the session's modules went on 2026-12-14; the moves of the refactor of 2026-12-16 came after it and are in the registry alone. The Python modules are listed by name in `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, which `tests/test_structure.py` reads.
```

The line that begins `*WORKING_AGREEMENT.md for substrate-ui, current`:

```
*WORKING_AGREEMENT.md for substrate-ui, current 2026-12-20. An Electron app over the Substrate library. Own signal vocabulary at `src/renderer/vocabulary/signals/versions/current.json` (v0.87, 182 tags); the library's names reach the UI only through generated files. The eight-word tone canon binds user-facing strings.*
```

3. Phrases in rows of the registry. Each old phrase stands once.

The row of `command_line/console.py`. Old:

```
Copied, not imported, from `substrate/cli/_common.py`, which keeps its own.
```

New:

```
The same numbers stand in `substrate_command_line/utils.py` of substrate, for its own command.
```

The row of `SessionProducers`. Old:

```
definition.py consumes the assembled pieces.
```

New:

```
`topology.py` takes the assembled pieces.
```

The row of `SessionTopology`. Old:

```
Delegates Producer assembly to `producers.py`, termination selection/refusal to `termination.py`, and Trigger construction to `triggers.py`; holds no state.
```

New:

```
Takes its Producers from `producers/registrations.py`, its termination from `termination.py` and its Triggers from `triggers/factories.py`; holds no state.
```

The row of the status line's text. Old:

```
Imports `lineDelta` and `Hunk` from `web/app/derive/inspector` until the views move gives them `web/views/line_diff.ts`.
```

New:

```
Imports `lineDelta` and `Hunk` from `src/renderer/views/line_diff.ts`.
```

If card 821 has written `src/renderer/` in the old phrase, the words around it are these.

The row of the source discovery of two checks. Old:

```
including `topologies` and `launch`, and retains
```

New:

```
`backend`, `topologies`, `command_line` and `scripts` among them, and retains
```

The row of the language View. Old:

```
(`records/session_record.is_closing_stop_reason`)
```

New:

```
(`session_records/session_record.is_closing_stop_reason`)
```

The row of the language child. Old:

```
since orchestration may not import the seam
```

New:

```
since `topologies/` imports nothing of `backend/`
```

The row of the drivers' fixtures. Old:

```
| The driver tests' owners: the `versions`, `probe` and `responders` fixtures |
```

New:

```
| The driver tests' owners: the fixtures `versions`, `probe`, `responders` and `cache` |
```

4. The row that begins `| The tests' session helpers:`, replaced whole by these three rows:

```
| The tests' session helpers: `session_config` (the three defaults deterministic sessions share) and `varied_text`; `make_registry` (the one place a test builds `Sessions`), its deterministic registry, `delegate_owners` and its one-turn helper; the capture driver and the one-turn runner; `calculator_ci_session`; the readers of a tool's arguments; the folders a session is given; a session in which a live model is given tools; the two shapes of a recorded turn | `tests/support/session_build.py`, `text.py`, `registry_build.py`, `session_turns.py`, `ci_session.py`, `tool_argument_calls.py`, `workspace_folders.py`, `live_tool_session.py`, `turn_shapes.py` | Hides how a test builds a `SessionConfig`, a registry and one scripted turn. Writes no state beyond `tmp_path`. |
| The tests' stand-ins for a model or a program: a driver that answers with the replies it was given, an Ollama driver that streams written chunks, a program that writes down its folder, a topology held at its second event, a run that sleeps while a stop begins, a session whose Predicate is slow, the command of the language child, a fault where a turn's thread is about to start, a watcher that takes a session's turn lock at a quit, and the skip of a test whose live model is out of reach | `tests/support/scripted_replies.py`, `scripted_ollama.py`, `folder_program.py`, `held_topology.py`, `run_windows.py`, `slow_predicate.py`, `language_stand_in.py`, `turn_threads.py`, `quit_lock_holder.py`, `live_models.py` | A stand-in that several folders' tests use is here, and one that a folder's tests use alone stands beside them. |
| The tests' readers of a served backend and of what stands beside it: what it wrote to its trace since a mark, the events of a workspace's watch, git in a repository a test has made, the made-up repositories of the checks' tests, and one frame of a record written without a run | `tests/support/server_trace.py`, `watch_stream.py`, `git_commands.py`, `gate_repositories.py`, `record_frames.py` | `serving.py` beside them starts the server and posts to it. Writes no state. |
```

5. Directly below the row that begins `| Python tests |`, one new row:

```
| The form of the Python: which modules there are, that no file is empty, that a package states its names, that errors stand in `exceptions.py` | `tests/test_structure.py` (hook `structure`) | Reads the tree from `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`. A card that adds, renames or removes a module changes its line there. Writes no state. |
```

### Content assertions

- Each replaced line stood once, and each new one stands once:

```
sh -c 'for opening in "*Current as of 2026-12-20" "- **Project type:**" "- **Primary languages:**" "- **Relationship to substrate:**" "- **Build:**" "- **Commit hook**" "The registry above holds the home" "*WORKING_AGREEMENT.md for substrate-ui, current 2026-12-20" "| The tests'"'"' session helpers:" "| The form of the Python:"; do test "$(grep -cF -- "$opening" WORKING_AGREEMENT.md)" -eq 1 || { echo "$opening"; exit 1; }; done'
```

- Nothing the old edition said of today is left:

```
sh -c '! grep -vE "^\| 20[0-9]{2}-" WORKING_AGREEMENT.md | grep -nE "21 hooks|one rule, .no-circular|four cycles|beyond the four|23 findings|18 tar|_common\.py|definition\.py consumes|reveal shell|.daemon/.\)|.launch.,"'
```

- The rows of the log did not change: `sh -c 'git show HEAD:WORKING_AGREEMENT.md | grep -E "^\| 20[0-9]{2}-" > "${TMPDIR:-/tmp}/log-1118"; grep -E "^\| 20[0-9]{2}-" WORKING_AGREEMENT.md | diff "${TMPDIR:-/tmp}/log-1118" -'`
- The hooks it names are the hooks there are:

```
uvx --from pre-commit==4.7.0 --with pyyaml python - <<'PY'
from pathlib import Path

import yaml

ids = [hook["id"] for repo in yaml.safe_load(Path(".pre-commit-config.yaml").read_text())["repos"] for hook in repo["hooks"]]
(line,) = [line for line in Path("WORKING_AGREEMENT.md").read_text().splitlines() if line.startswith("- **Commit hook**")]
assert len(ids) == 22 and all(f"`{name}`" in line for name in ids), [name for name in ids if f"`{name}`" not in line]
PY
```

- The modules of the tests it names are the modules there are: `sh -c 'for module in tests/support/[a-z]*.py; do case "$module" in */test_*) ;; *) grep -qF "$(basename "$module")" WORKING_AGREEMENT.md || { echo "$module"; exit 1; };; esac; done'`
- The standing check reads folders that are there: `sh -c 'for place in server.py backend src/renderer/index.html src/renderer/app src/renderer/window src/renderer/editor src/renderer/views src/renderer/surface src/renderer/controller; do test -e "$place" || exit 1; done'`
- The known violations hold no cycle: `sh -c '! grep -q "\"no-circular\"" .dependency-cruiser-known-violations.json'`

### Command exit codes

- `uv run --project . python scripts/checks/check_server_refs.py` returns 0
- `uvx pre-commit@4.7.0 run gitleaks` returns 0, with the two files staged

## observation contract

None; the card changes no behavior.

## rules

- The kit's hard rule 7: the registry names which file holds what.
- 16: the list of modules has one home, the form, and this file points to it.

## done criteria

A person who reads the identity, the commands and the registry finds each thing where they say it is.

## notes

If a module of `tests/support/` is not named when the fifth assertion runs, its row is missing: the builder stops and reports its name (E4).

**Left as they are.** Two bullets of "Documents" give directions of the Architect of 2026-12-13 and 2026-12-14, with the editions that were current then. Rows that say where a module stood before, after "was" and "were", tell no untruth. Rows that name a plan for later ("until window-editor W3", "planned: `pty.ts`") are the app's own plan for its window and hosts, which this refactor does not carry out. The sprints in parentheses after a tool say when it was chosen. The figures in the bridge mappings are measurements with their dates.

`process/archive/` holds the editions from before each earlier change of this kind, and the allowlist of `.gitleaks.toml` is there for the one value they repeat.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One document, one concept.
