# RUNBOOK: the refactor of substrate and substrate-ui

*The entry point. A session that knows nothing of this work starts here, and needs nothing that is not named here. Brought up to date at the close of every pass (checklist G5).*

## What this is

`substrate` is a Python library for dataflow. `substrate-ui` is an Electron and React app that runs on it. They are two git repositories. The refactor changes substrate's code until it holds only substrate's real parts, to established Python standards; substrate-ui adapts last; both work after every pass. The parts are Producer, Event, Bus, View, Predicate, Trigger, Route, TerminationPolicy and the run record. A Topology arranges them and holds them all.

## Where it stands

*2026-12-21.*

| Pass | What it does | State |
| --- | --- | --- |
| 1 | files and folders to Python standards (substrate) | closed, `pass-1/CLOSE.md` |
| 2 | one representation of each thing (substrate) | closed, `pass-2/CLOSE.md` |
| 3 | the concepts: the parts, the Bus, the run (substrate) | closed, `pass-3/CLOSE.md` |
| 4 | the examples and the command line (substrate) | closed, `pass-4/CLOSE.md`; what it dropped is back, `pass-4/PASS-4.1.md` |
| 5 | the example topologies come into one folder, and the tools and the session's code out of the tool loop; substrate-ui adapts; the packages that are not the library leave it | closed, `pass-5/CLOSE.md` |
| 6 | the old forms go; the specs are amended | started 2026-12-21; branch `pass6` from substrate `36196eba` and substrate-ui `f188eacc`; cards 001–024, 041–050, 081–095, 131–137, 161–165, 191–202, 221–228, 251–255, 261–266 written; `pass-6/BUILD-ORDER.md` is line F then G; P2 not given |
| after 6 | the annotations come out of both repositories | not started |

New and old forms stand side by side from pass 3 to pass 6, on purpose: a new form is added, its callers move to it, and the old form is deleted in pass 6. Pass 5 moved the callers. The old forms remain until pass 6.

Pass 5 began with 629 cards. Under E5, cards 116, 134, 180, 227, 238 and 401 were recut into one-file stages: 1124–1125 replace 116, 1126–1127 replace 134, 1141–1142 replace 180, 1143–1145 replace 401, 1146–1148 replace 227, and 1152–1154 replace 238. Those six originals were not built. Each record is in `pass-5/DECK-recut-NNN.md`. Additive 1151 owns the record follower found during 339; its review is in `pass-5/DECK-record-follower.md`. The active count was 639. Lines A–S of `pass-5/BUILD-ORDER.md` are built.

G1 ran on substrate `86d787ef` and substrate-ui `f188eacc`. `pass-5/CLOSE.md` holds every command, its exit, the plan's gate and the extra searches. The named machine failures are cursor-agent not logged in, Claude's weekly limit (resets 2026-12-23 11:00 America/Los_Angeles), and Codex out of workspace credits. Conformance 06 A1.1 stays deferred.

On GitHub each pass is the branch `refactor/pass-N` of both repositories. Commits of a live pass are pushed there as they land. Pass 5 is `main` in both: substrate `36196eba`, substrate-ui `f188eacc`. A merge of pass 6 to `main` needs the Architect's word.

## What to read, in order, each in full

Everything here is in this folder unless a path says otherwise. `<root>` is `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration`.

1. `DIRECTIONS-2026-12-16.md`: what the Architect has ruled. It governs everything below it.
2. `PLAN-2026-12-16-refactor-direction-r4.md`: the passes, what each changes, and the gate each must meet.
3. `PROCESS-2026-12-16-pass-to-sprint-cards-r5.md`: the checklist that turns a pass into cards, reviews them, builds them and closes the pass. It is followed item by item.
4. `<root>/standards/python-form.md`: how the code is laid out and written.
5. `FORM-substrate.md`: where every module of substrate goes. `tests/test_structure.py` reads its target tree.
6. `<root>/sdd-kit-3/AGENTS.md` and `<root>/sdd-kit-3/templates/SPRINT_CARD.md`: the method and the card.
7. The last pass's `CLOSE.md`: what it left for later passes.
8. In a pass that changes substrate-ui: `<root>/standards/python-form-template.md`, which is filled for it as `FORM-substrate-ui.md` (checklist F4), and the rules of its `WORKING_AGREEMENT.md`.

`superseded/` holds replaced rounds, and a finished pass's `cards/` and `DECK-*.md` are its record. Neither is read to begin a new pass, except where the checklist names them.

A summary of these documents is not the documents. A session whose context was summarized reads them again before it plans or builds.

## Rules that hold in every pass

- The work is the execution of the plan. Where the plan has a gap, the gap is filled and recorded as a gap. A report says which of the two it describes.
- Nothing starts without the Architect's approval: not the card-writing (P1), not the build (P2). A push, a merge to `main` or a release needs its own approval.
- A question is answered before any command runs, and the answer is the whole reply.
- Nothing is added that the directions, the plan or the Architect did not ask for. No other product is a source for what a part is.
- `process/BLACKBOARD.md` and `BLACKBOARD.md` are written only when the Architect says so. Both hold passes 1 to 4.
- Code holds no comment but one description at the top of a file, and no new `@dataclass`.
- A commit message describes the change. It names no person, no agent and no model, and has no `Co-Authored-By` or "Generated with" line.
- Writers and reviewers run on Opus, builders on Sonnet. An agent starts no other agent.
- For the Codex recovery of pass 5, the Architect approved `gpt-6.1-sol` builders in place of Sonnet on 2026-12-20. The supervisor–builder process, briefs, checks and isolation remain the same.
- Every agent gets its prompt in the one form of the checklist, "The briefs": the same parts in the same order, filled in and not rewritten.

## Where the kit says otherwise

`sdd-kit-3/AGENTS.md` is the method in general. In this refactor the directions and this runbook win:

- The kit waits for no "go". Here P1 and P2 wait for the Architect's.
- The kit writes `BLACKBOARD.md` at a first session and at every close. Here the deck, `CLOSE.md` and this file hold the record, and the blackboard waits for the Architect's word.
- The kit's `signals/0.1.json` is `process/signals/current.json` in substrate, and its `BLACKBOARD.md` and `WORKING_AGREEMENT.md` are under `process/`.
- A card that preserves behavior has no signal contract, and so no Rubber Duck Pass.

## How a Topology is written

A named class that holds its parts. Its `__init__` takes the topology's own parameters, builds the Producers, Views, Triggers, Routes and TerminationPolicy, and hands them to `super().__init__(...)`. The Bus is not passed in: the Topology makes it from the other parts, and it is `topology.bus`. The topology runs itself: `await Debate(rounds=3).run(record_root)`. Only the topology is subclassed; every part is an instance.

## Where the code is

| Folder | Branch | Use |
| --- | --- | --- |
| `<root>/substrate` | `main` (`36196eba`, pass 5) | matches GitHub `main`; **not the pass-6 worktree** |
| `<root>/substrate-ui` | `main` (`f188eacc`, pass 5) | matches GitHub `main`; the pre-refactor tip is `pre-refactor-main` |
| `<root>/worktrees/pass1`, `pass2`, `pass2-readers` | `pass1-run2`, `pass2`, `pass2-readers` | closed passes |
| `<root>/worktrees/pass3/substrate`, `.../substrate-ui` | `pass3-run2` in both | closed pass |
| `<root>/worktrees/pass4/substrate`, `.../substrate-ui` | `pass4` in both | closed pass |
| `<root>/worktrees/pass5/substrate`, `.../substrate-ui` | `pass5` in both | closed pass, cut from the end of pass 4 |
| `<root>/worktrees/pass6/substrate`, `.../substrate-ui` | `pass6` in both | this pass, cut from the end of pass 5 |

Each pass works in its own folder beside these:

```
R="<root>"; mkdir "$R/worktrees/pass5"; cd "$R/worktrees/pass5"
git -C "$R/substrate"    worktree add -b pass5 "$PWD/substrate"    pass4
git -C "$R/substrate-ui" worktree add -b pass5 "$PWD/substrate-ui" pass4
ln -s ../../sdd-kit-3 sdd-kit-3; ln -s ../../standards standards
cd substrate-ui && npm ci && bash scripts/release/install-local-substrate.sh
```

substrate-ui runs on an installed copy of the substrate beside it. After any change to substrate, `bash scripts/release/install-local-substrate.sh` installs it again.

## Builders side by side

Each chain of cards that needs nothing of another gets its own worktree, cut from the pass's branch (checklist E2). `../standards`, `../sdd-kit-3` and `../substrate-ui` are linked beside it, because cards name them so. Every prerequisite is checked before a chain is sent out, also when a card is held back from one.

```
W=<scratch>/build/<chain>; mkdir -p $W
git worktree add -b pass5-<chain> $W/substrate pass5
ln -s "$R/sdd-kit-3" $W/sdd-kit-3; ln -s "$R/standards" $W/standards; ln -s "$R/worktrees/pass5/substrate-ui" $W/substrate-ui
```

Tests with a live model take turns, or they miss their time limits: `lockf -k <scratch>/build/ollama.lock <command>`. After each merge the linter, the type checker, the import contracts, the structure test and the tests of what changed run on the merged code.

## Commit

```
git -c core.hooksPath=.githooks commit -m "pass 5, card NNN: <what it does>"
```

The setting is given on the command because the worktrees share one git config. The hook runs the format, lint, type and structure checks. It is never skipped.

## Every test

They run at the close of a pass, once, when no known fault is left (G1, G1a). A card runs only the tests of what it changes (C8). Every command exits 0, but for what `cursor-agent` touches: it is not logged in on this machine, so the flow `cli_discovery`, and with it the conversations' exit code, fails on it alone.

**substrate**, from its folder. `U` stands for `uv run --locked --extra dev --python 3.12`.

```
U ruff check .            U ruff format --check .
U mypy                    U lint-imports
U python scripts/strip_comments.py --check
U pytest tests/test_structure.py
U substrate conformance
U python scripts/diff_regenerated_records.py
U pytest tests research/tests                                   about 8 minutes
```

**substrate-ui**, from its folder, after `bash scripts/release/install-local-substrate.sh`:

```
uv run --project . python -m pytest tests -q -p no:cacheprovider          about 10 minutes
npm run build
npm run test:unit
npm run test:harness-library
npx tsx harness/run_gates.ts --set electron                               the app's windows, about 35 minutes
npx tsx harness/run_gates.ts --names "$(npx tsx -e 'import {gateIndex as g} from "./harness/gate_index"; console.log(g.filter(e => !e.sets.includes("electron") && !e.desktop && (e.kind === "gate" || e.kind === "node") && !["packaged_app_smoke", "file_service_parity"].includes(e.name)).map(e => e.name).join(","))')"
UV_PYTHON=3.14.4 UV_PROJECT_ENVIRONMENT=/tmp/python314 npx tsx harness/run_gates.ts --names file_service_parity
```

With a real model. `claude`, `codex` and Ollama must be logged in; the cases of `cursor-agent` are left out:

```
SUBSTRATE_LIVE_DRIVER_TESTS=1 uv run --project . python -m pytest tests/orchestration/drivers/test_harness_driver_profiles.py tests/orchestration/prompts/test_length_tone_real_model.py tests/orchestration/prompts/test_compaction_real_drivers.py -k "not cursor-agent" -q -p no:cacheprovider
```

The built app, signed but not installed:

```
bash scripts/release/fetch-python-runtime.sh
npx electron-builder --mac --config electron-builder.config.js -c.mac.notarize=false
export SHAKEOUT_APP="$PWD/dist-electron/mac-arm64/Substrate.app"
codesign --verify --deep --strict "$SHAKEOUT_APP"
npx tsx harness/shakeout/packaged_app_smoke.ts
npx tsx harness/shakeout/lifecycle_gates.ts
SHAKEOUT_AXIS=ABC SHAKEOUT_DRIVER=default SHAKEOUT_RUNS=1 npx tsx harness/run_flows.ts
```

On the visible desktop, with the installed Substrate open. These open windows:

```
npm run pack:next
SUBSTRATE_TEST_DESKTOP=1 npx tsx harness/run_gates.ts --names new_window,two_installs
```

Four things to know when reading the results:

- A session started from Claude Code carries `CLAUDECODE` and `CLAUDE_*` variables. They are unset before the live and app tests.
- `tool_grep` in the conversations fails now and then: the model says it searched when it did not. The tool works.
- `editor_follow` asks a live model for an edit, and fails when the model does not make it. The kept record of the session says whether the model called `edit_file`.
- The index's entries of kind `measurement` judge nothing, and are never run for a pass.

## Open the app

On its own sessions, beside the installed app. One app holds a `SUBSTRATE_HOME` at a time, and a second one on the same folder quits without a word, so each pass's build has its own:

```
open -n --env SUBSTRATE_HOME="$HOME/.substrate-pass4" "<root>/worktrees/pass4/substrate-ui/dist-electron/mac-arm64/Substrate.app"
```

## To begin the next pass

1. Read the documents above, in full.
2. Ask the Architect to approve card-writing for the pass (P1), and stop until the answer.
3. On approval, make the pass's worktree, and work the checklist from F1.
