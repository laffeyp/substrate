---
id: 1123
status: pending
phase: 5
pass_kind: functional
---

# Sprint 1123 — nothing of the app is lost since `main`

*Committed in substrate-ui.*

## scope

`scripts/checks/offer_changes.toml` holds each option of the app that has another name since `main`, beside the line of the plan that names the change. With it `../substrate/scripts/compare_offers.py` finds no route, command, option, application, input, session tool, event, field or value lost, and no default changed. The events of the tools, which `main` took from substrate, are compared with the session's own.

## prerequisites

- 1122, committed in substrate
- every other card of substrate-ui

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "Pass 5" and its gate
- `../substrate/scripts/compare_offers.py`, `../substrate/scripts/offers.py`

## signal contract

### Emits

- none; a list that a script reads

### Consumes

- the files under `context_files`

### Invariants

- An offer is in the list only if it has another name, and its successor does what the old one did.

## artifact contract

### Files created

- `scripts/checks/offer_changes.toml`

### Files modified

- `WORKING_AGREEMENT.md`, one new row

### Edits

1. **`scripts/checks/offer_changes.toml`**, new:

```toml
# The names the app offered on main that have moved, for ../substrate/scripts/compare_offers.py.
#
# Each `line` stands word for word in the plan of the refactor,
# ../substrate/process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md.

[[ruling]]
line = "`scripts/` holds 41 files, one folder per group"
[ruling.moved]
"scripts/assay_length_drift" = "scripts/archive/assay_length_drift"
"scripts/read_trace" = "scripts/development/read_trace"
"scripts/run_best_of_n_verified" = "scripts/development/run_best_of_n_verified"
"scripts/run_fanout_review" = "scripts/development/run_fanout_review"
"scripts/run_research_sweep" = "scripts/development/run_research_sweep"
```

2. **`WORKING_AGREEMENT.md`**, directly below the row that begins `| The form of the Python:`:

```
| What the app offered at one commit and lacks at another: its routes, commands and options, applications and their inputs, session tools and their arguments, session events and their fields | `../substrate/scripts/compare_offers.py BEFORE AFTER scripts/checks/offer_changes.toml`, run from here; from `main`, also with `--tool-events ../substrate pass1-before-build` | The program is substrate's; the list of what moved, each beside the line of the plan that names it, is this repository's. Run at the close of a pass. |
```

### Content assertions

- Each line of the list is in the plan:

```
uv run --project . python - <<'PY'
import tomllib
from pathlib import Path

plan = Path("../substrate/process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md").read_text()
for ruling in tomllib.loads(Path("scripts/checks/offer_changes.toml").read_text())["ruling"]:
    assert ruling["line"] in plan, ruling["line"]
PY
```

- The list hides nothing: without it the same comparison fails.

```
sh -c 'empty="$(mktemp)"; echo "ruling = []" > "$empty"; uv run --project . python ../substrate/scripts/compare_offers.py main HEAD "$empty" --tool-events ../substrate pass1-before-build > /dev/null; test $? -eq 1'
```

- `--host` and `--port` of `server.py` stand for what they stood for. The comparison reads their defaults as the names `HOST` and `PORT`, so the values are read here:

```
env -u SUBSTRATE_DAEMON_HOST -u SUBSTRATE_DAEMON_PORT uv run --project . python -c 'import server; assert (server.HOST, server.PORT) == ("127.0.0.1", 8765), (server.HOST, server.PORT)'
```

- The three applications whose manifests substrate held before the refactor are the app's now, with every input and default they had:

```
uv run --project . python - <<'PY'
import sys
from pathlib import Path

sys.path.insert(0, "../substrate/scripts")
from offers import sources_at


def inputs(repository, commit, folder):
    found = sources_at(Path(repository), commit).manifests(folder)
    return {manifest["name"]: manifest["inputs"] for manifest in found.values()}


before = inputs("../substrate", "pass1-before-build", "src/substrate/examples/manifests/")
after = inputs(".", "HEAD", "backend/applications/manifests/")
assert sorted(before) == ["best_of_n_verified", "code_review", "research_sweep"], sorted(before)
assert all(after.get(name) == given for name, given in before.items()), (before, after)
PY
```

### Command exit codes

- `uv run --project . python ../substrate/scripts/compare_offers.py main HEAD scripts/checks/offer_changes.toml --tool-events ../substrate pass1-before-build` returns 0

## observation contract

The comparison prints each option that moved under the line of the plan, then `363 offers before, 28 changes named by a line above`, and no line that begins with `LOST` or `CHANGED`. The supervisor puts this output into `CLOSE.md`, which the plan's gate asks for.

## rules

- 12: the program of substrate reads the app, and no second one is written.
- 16: each change stands once, beside its reason.

## done criteria

Everything `main` offered is offered at the end of the pass, under its name or the one the list gives.

## notes

In substrate-ui the state from before the refactor is `main`, `ca6087b5` of 2026-12-16 (`RUNBOOK.md` of the planning folder, "Where the code is"). The first commit after it on the way to HEAD is `9bc1a26b`, card 470 of pass 1. `origin/main`, `67c0089e` of 2026-12-14, is older and is in the history of `main`; on 2026-12-20 the program read the same 363 offers there, 26 of them the tool events of substrate, so one run is enough. `pass1-before-build` is the name of substrate's state, and the app has no branch of that name.

The comparison reads HEAD. The list itself changes nothing that is read, so the result is the same before and after this card is committed.

If the command prints a line that begins with `LOST` or `CHANGED`, an earlier card has dropped something or changed a default. The builder stops and reports the line (E4); no ruling is written to make the command pass.

**What the program does not read.** On `main` a person or a program could also reach these, and a loss among them is not told here. The tests and gates of G1 run the app, but none of them lists a kind whole:

- of a request: the keys of its query (24 by a search of `daemon/`) and of its body (35), and the fields of an answer;
- the variables of the environment that the server, the commands, the session and the Electron processes read, such as `SUBSTRATE_HOME` and `SUBSTRATE_DAEMON_SOCK`;
- the keys of `config.toml`: `[defaults]`, `[daemon]`, `[session]` and `[driver]`;
- the slash commands: 9 in `command_line/chat.py`, and those of the window in `slash_commands.ts` with their other names, such as `/driver` for `/model`; the 13 commands of the app's menu and its 6 native channels;
- the 58 scripts of `package.json`, the arguments a script reads from `sys.argv`, the options `--notarize` and `--install` of `release.sh`, and the options of `harness/observation/observe.py`, which card 905 compares itself;
- the 7 projections of a record, in `session_records/views.py`;
- the fixed words of the session that stand outside `events.py`, 28 enums, among them those an event holds as its value, such as `ParkReason`;
- the types of fields, the keys of a manifest besides its name and inputs, and the 16 files of the shipped guidance bundles.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One list, one concept.
