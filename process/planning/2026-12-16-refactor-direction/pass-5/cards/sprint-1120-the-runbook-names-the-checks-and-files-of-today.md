---
id: 1120
status: pending
phase: 5
pass_kind: docs
---

# Sprint 1120 — the runbook names the checks and files of today

*Committed in substrate-ui.*

## scope

`RUNBOOK-2026-12-18-project-r13.md` names the files, folders, hooks and baselines that are there after this pass, points to no line by its number, and names substrate's runbook of today. Its text from before the pass is kept in `process/archive/`.

## prerequisites

- 601, 602, 691, 692, 821–823, 851, 949 (change lines of the runbook by command)
- 402, 404 (what counts as a clean checkout of substrate)
- 420 (adds contracts), 902 (the lists of gates), 1114–1118
- 1085, committed in substrate (the new round of its runbook)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `RUNBOOK-2026-12-18-project-r13.md`
- `WORKING_AGREEMENT.md`, "Documents"
- `.pre-commit-config.yaml`, `.github/workflows/ci.yml`, `scripts/release/release.sh`, `audit-ci.jsonc`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No command a person is told to run changes what it does.
- What the runbook says was run or read on a date stays as it was said, with its output.

## artifact contract

### Files created

- `process/archive/RUNBOOK-2026-12-18-project-r13-before-refactor-pass-5.md`

### Files modified

- `RUNBOOK-2026-12-18-project-r13.md`

### Edits

Run from the root of the repository.

1. The text the pass began with:

```
git show c8944615:RUNBOOK-2026-12-18-project-r13.md > process/archive/RUNBOOK-2026-12-18-project-r13-before-refactor-pass-5.md
git add process/archive/RUNBOOK-2026-12-18-project-r13-before-refactor-pass-5.md
```

2. In `RUNBOOK-2026-12-18-project-r13.md`, each line below is named by its first words, which no other line of its section has, and is replaced whole.

**The head.** The line that begins `*2026-12-19, round 13`:

```
*2026-12-20, round 13, changed in place. Its text of 2026-12-19 is `process/archive/RUNBOOK-2026-12-18-project-r13-before-refactor-pass-5.md`, and that of 2026-12-18 `process/archive/RUNBOOK-2026-12-18-project-r13-before-substrate-r7.md`. Earlier rounds: `process/archive/` and `process/planning/2026-10-11-before-distribution/superseded/`. Where this runbook and `../sdd-kit-3/AGENTS.md` differ, `AGENTS.md` governs.*
```

The line that begins `*What changed from round 12`:

```
*What changed in place on 2026-12-20: pass 5 of the refactor of 2026-12-16 moved the app to `src/`, the server to `backend/` and the scripts to one folder for each purpose, and substrate installs several packages. The paths, the list of hooks and the link to substrate's runbook follow. No chapter was run again for it: every date and output below is that of round 12 or before.*
```

The line that begins `| Last updated |`:

```
| Last updated | 2026-12-20 |
```

**1.4 The code.** The list, from the line that begins ``- `src/main/index.ts`, `src/main/` `` to the line ``- `tests/` ``:

```
- `src/main/index.ts`, `src/main/` (among them `backend_process.ts`, which starts the backend), `src/preload/index.ts`, `src/window_host/`, `src/service_host/`, `src/shared/`
- `server.py`, `backend/` (among them `applications/`)
- `topologies/session/`, `command_line/`
- `src/renderer/index.html`, `src/renderer/main.tsx`, `src/renderer/app/`, `src/renderer/window/`, `src/renderer/editor/`, `src/renderer/controller/`, `src/renderer/views/transcript/`
- `harness/shakeout/`, `harness/gates/`, `harness/run_gates.ts`, `harness/gate_index.ts` and its lists in `harness/gate_index/`
- `tests/`
```

**1.5 The build system.** The line that begins ``- `scripts/release/fetch-python-runtime.sh` ``:

```
- `scripts/release/fetch-python-runtime.sh`, `scripts/release/install-local-substrate.sh`, `scripts/release/sync-kernel.sh`
```

**1.6 The kernel.** The line that begins `` `../substrate/` has its own runbook ``:

```
`../substrate/` has its own runbook, `../substrate/RUNBOOK-2026-12-20-substrate-r8.md`. Its `CLAUDE.md` imports the same kit and names its records under `process/`. This repository reaches it only through its public names (the contract "substrate-ui imports substrate through public names only" of `.importlinter`) and through the packages installed beside it.
```

**2 Inventory.** The lines that begin `| Electron main |`, `| Backend tests |`, `| Baselines |`, `| Client specs |` and `| Gates |`:

```
| Electron main, preload and the two hosts | `src/main/`, `src/preload/`, `src/window_host/`, `src/service_host/`; main starts at `src/main/index.ts` (compiled into `dist-main/`) |
```

```
| Python tests | `tests/`, one folder for each of `backend/`, `command_line/`, `topologies/`, `harness/` and `scripts/` |
```

```
| Baselines | `eslint-suppressions.json`, `.dependency-cruiser-known-violations.json`, `gitleaks-baseline.json`, and in `scripts/checks/`: `complexity_baseline.json`, `dead_code_baseline.json`, `baselines/file_size.json`, `baselines/names.json`, `baselines/private_imports.json` (chapter 8A) |
```

```
| Client specs | the `__tests__/*.spec.ts` folders that `test:unit` of `package.json` names, under `src/renderer/` and `src/main/` |
```

```
| Gates | `harness/shakeout/`, `harness/gates/`; every one has an entry in a list of `harness/gate_index/` |
```

**5.1 Verification.** In the line that begins ``- `/Applications/Substrate.app/Contents/Info.plist`: `CFBundleVersion` is``, old:

```
(`electron-builder.config.js`, the `buildVersion` entry, lines 132 — 138)
```

New:

```
(`electron-builder.config.js`, the `buildVersion` entry)
```

**5, step 8.** In the line that begins ``| 8 | `npm run pack:runtime` ``, old:

```
A dirty kernel `src/` or `pyproject.toml` writes
```

New:

```
A dirty `src/`, `example_topologies/` or `pyproject.toml` of the kernel writes
```

**6 Build and release.** The paragraph that begins `` `scripts/release/release.sh --notarize --install` ``:

```
`scripts/release/release.sh --notarize --install`, from this repo. Any stage fails, nothing lands. The stages, as the description at the top of the script gives them:
```

The line that begins `| 1 clean trees |`:

```
| 1 clean trees | `git status --porcelain` on `substrate-ui/` (outside `runs/packaged/` and `captures/`) and on `src/`, `example_topologies/` and `pyproject.toml` of `../substrate`. Both must be empty. |
```

**7 Day-to-day development.** The line that begins `- Backend source:`:

```
- Backend source: edit `server.py`, `backend/`, `topologies/`, `command_line/`. Restart `npm run electron`.
```

The line that begins `- Library source:`:

```
- Library source: edit `../substrate/src/` or `../substrate/example_topologies/`, then `bash scripts/release/install-local-substrate.sh` here. The install is non-editable; without the rerun this repository keeps the old library.
```

**8 Tests only.** In the line that begins ``- `npm run gates:electron` ``, old: ``listed in `harness/gate_index.ts` `` — new: ``of the index `harness/gate_index.ts` ``.

**8A Checks.** At the end of the paragraph that begins `Every check this repository runs, where it runs`, one sentence more:

```
 The tables were brought up to the files of 2026-12-20 after pass 5 of the refactor.
```

**8A.1.** In the paragraph that begins ``The list is `.pre-commit-config.yaml` ``, old: `21 hooks, 19 of them` — new: `22 hooks, 20 of them`.

The lines that begin ``| `eslint-directive-reasons` |``, ``| `import-cycles` |``, ``| `import-layers` |`` and ``| `gate-index` |``:

```
| `eslint-directive-reasons` | every `eslint-disable` comment in `harness/` and `src/` states its reason after `--`; fails when either folder holds no file | none | grep, in the hook entry |
```

```
| `import-cycles` | no circular import, and no import between the parts of `src/` and `harness/` that a rule of `.dependency-cruiser.cjs` refuses, beyond the known violations | `.dependency-cruiser-known-violations.json` | `npm run --silent cycles` (dependency-cruiser 17.4.3) |
```

```
| `import-layers` | the contracts of `.importlinter`, which `grep -c '^\[importlinter:contract' .importlinter` counts: the layers of the backend and of the session, public Substrate names only, no example topology in `topologies/`, language-analysis isolation | none | `uv run --project . lint-imports` |
```

```
| `gate-index` | every gate file has an entry in a list of `harness/gate_index/` and every entry a tracked file | none | `uv run --project . python scripts/checks/check_gate_index.py` |
```

One new line, directly below the line that begins ``| `import-layers` |``:

```
| `structure` | the Python modules are those of the form, no file is empty, every package states its names, errors stand in `exceptions.py`, test folders mirror the code | none; the form is `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md` | `uv run --project . python -m pytest tests/test_structure.py -q -p no:cacheprovider` |
```

**8A.2.** In the line that begins ``| `audit` |``, old: `the 18 tar advisory ids` — new: `the 21 tar advisory ids`.

**8A.4.** In the line that begins ``- **The tar advisories in `audit-ci.jsonc` ``, old: `The file lists 18 ids, all fixed only in tar 8` — new: `The file lists 21 ids, all fixed only in tar 8`.

**8A.4.** In the line that begins `- **The Electron checklist review is redone when`, old: ``when `src/main/index.ts` or `src/preload/index.ts` changes.`` — new: ``when a file of `src/main/` or `src/preload/` changes.``

**9 Working with the Architect.** In the line that begins `- Each ask is written into the roadmap`, old: ``(`WORKING_AGREEMENT.md` line 162)`` — new: ``(`WORKING_AGREEMENT.md`, "Working with the Architect")``.

**10 Troubleshooting.** In the line that begins ``| `fetch-python-runtime.sh`: `VERIFICATION BUILD` |``, old:

```
`../substrate/src/` or `pyproject.toml` is dirty
```

New:

```
`src/`, `example_topologies/` or `pyproject.toml` of `../substrate` is dirty
```

**13 Conventions.** The line that begins `- No in-place edits to planning files`:

```
- No in-place edits to planning files, specs or memory bodies: new round, new file. This runbook and the other ground files are edited in place, and the prior text goes to `process/archive/` (`WORKING_AGREEMENT.md`, "Documents").
```

**15 Session startup.** The four lines that begin `10. `, `11. `, `12. ` and `13. ` inside the block:

```
10. src/main/index.ts, src/main/, src/preload/index.ts, src/window_host/, src/service_host/, src/shared/, server.py, backend/
11. topologies/session/, command_line/
12. src/renderer/index.html, src/renderer/main.tsx, src/renderer/app/, src/renderer/window/, src/renderer/editor/, src/renderer/controller/, src/renderer/views/transcript/
13. harness/shakeout/, harness/gates/, harness/gate_index.ts, harness/gate_index/, tests/
```

### Content assertions

- Every path the runbook gives is there, but in "Known failures", which tells of 2026-12-16, and but for what a build makes:

```
uv run --project . python - <<'PY'
import re
from pathlib import Path

text = Path("RUNBOOK-2026-12-18-project-r13.md").read_text()
before, _, rest = text.partition("### 10.1 Known failures")
text = before + rest.partition("\n## 11.")[2]
places = r"(?:\.\./substrate/|src/|backend/|topologies/|command_line/|harness/|tests/|scripts/|process/|RUNBOOK-)"
named = set(re.findall(rf"(?<![\w./~-])({places}[\w./-]*[\w/])", text))
missing = sorted(name for name in named if not Path(name).exists())
assert len(named) > 40 and not missing, missing
PY
```

- The table of hooks is the list of hooks, in its order:

```
uvx --from pre-commit==4.7.0 --with pyyaml python - <<'PY'
import re
from pathlib import Path

import yaml

table = Path("RUNBOOK-2026-12-18-project-r13.md").read_text().split("### 8A.1")[1].split("### 8A.2")[0]
rows = re.findall(r"^\| `([\w-]+)` \|", table, re.M)
hooks = [hook["id"] for repo in yaml.safe_load(Path(".pre-commit-config.yaml").read_text())["repos"] for hook in repo["hooks"]]
assert rows == hooks, (rows, hooks)
PY
```

- The review of Electron's checklist covers both folders: ``grep -qF 'is redone when a file of `src/main/` or `src/preload/` changes.' RUNBOOK-2026-12-18-project-r13.md``
- The number of advisories is the file's: `sh -c 'test "$(grep -cE "^ *\"GHSA-" audit-ci.jsonc)" -eq 21'`
- Nothing points to a line by its number, and nothing old is left: `sh -c '! grep -nE "lines [0-9]+ —|md. line [0-9]+|2026-12-19-substrate-r7|known four|21 hooks|18 tar|18 ids|launch/|(^|[^.-])\belectron/|daemon/" RUNBOOK-2026-12-18-project-r13.md'`
- What was run on a date did not change:

```
bash -c 'part() { sed -n "/^### 10.1 Known failures/,/^## 11/p;/^| Last run end to end/p"; }; diff <(git show HEAD:RUNBOOK-2026-12-18-project-r13.md | part) <(part < RUNBOOK-2026-12-18-project-r13.md)'
```

### Command exit codes

- `uv run --project . python scripts/checks/check_server_refs.py` returns 0
- `uvx pre-commit@4.7.0 run gitleaks` returns 0, with the two files staged

## observation contract

None; the card changes a document.

## rules

- 16: a number that a command can give is given by the command; a place in a file is named by its section and not by its line.

## done criteria

A person who works a chapter of the runbook meets no path, count or line that is out of date.

## notes

The convention in chapter 13 said that this runbook is never edited in place, where `WORKING_AGREEMENT.md`, "Documents", says that it is, with its prior text in `process/archive/`. Cards 601 to 949 and the round itself follow the second, so the convention now says the same.

The fourth assertion names what a search finds in the runbook today. If it prints a line that is right as it stands, such as a path below `node_modules/electron/`, the builder stops and reports it (E4).

The rule that the review of Electron's checklist is made again when main or the preload script changes was written when one file held all of main. The windows it speaks of are made in `src/main/windows/` now, so it names the two folders (approved with the build, 2026-12-20).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One document, one concept.
