# The order in which pass 6 is built

*A builder takes the cards of one line, in the order the line gives. A line starts when the lines it waits for are merged into `pass6`. Each card says which repository it is committed in; the column says where most of a line goes.*

Every prerequisite of every card was read against this order: none names a card built later.

The pre-commit hook runs whole-tree `mypy` and `lint-imports`. A card that deletes a name still imported, or a module still named in `pyproject.toml`, does not commit. This order is that commit-green path. Cards drop pytest of files a later card rewrites; the hook does not run those files.

## 1. Specs, API prose, and UI G0 — beside each other, at the start

Markdown and no-op cards. Substrate source is still the pass-6 cut, so the hook stays green.

| Line | Cards, in order | Repository | Waits for |
| --- | --- | --- | --- |
| A | 131–137 | substrate | — |
| B | 161–165 | substrate | — |
| C | 193–202 | substrate | — |
| D | 221–228 | substrate-ui | — |
| E | 050 | substrate | — |

Card 191 is not on C: it greps `pyproject.toml` after 266. Card 192 is not on C: it edits `FORM-substrate.md`, which line F also edits.

## 2. Substrate source, one line

Package faces, then alias deletions, then the CLI caller, then import-linter tokens, then module deletions. `Topology.external` and `Runtime.resume(..., resume_event=)` leave after their last src callers.

| Line | Cards, in order | Repository | Waits for |
| --- | --- | --- | --- |
| F | 011, 012, 013, 005, 006, 007, 001, 003, 002, 004, 008, 262, 266, 191, 014, 015, 016, 018, 017, 009, 010, 261, 020, 021, 022, 019, 023, 024, 192 | substrate | — |

- 011–013, 005–007 drop re-exports while the aliases and `Fragment` still exist.
- 001, 003, 002, 004 delete the aliases after those faces.
- 008 drops `RunStarted.baseline` and the `baseline=` keyword in `topology/runtime.py`.
- 262 stops `substrate_command_line/resume.py` calling `Runtime.resume(..., resume_event=)` before 010 deletes that method (`src/substrate_command_line` is in the mypy set).
- 266 drops import-linter tokens before any named module is deleted. 191 greps after 266.
- 014–018 and 017 delete `*.definition` / old producer paths after 266.
- 009 deletes `Fragment` / `external` / `baseline` after 011, 012, and 017.
- 010 deletes `inject_event` and `resume(..., resume_event=)`; `_resume_bootstrap` calls `initial_start` only.
- 261 retargets `test_describe.py` before 020 deletes `producer/embedded.py`.
- 020, 021, 022, 019, 023 tear down `runtime/` and `embedded.py`. 022 also clears `runtime/__init__.py` imports. 023 deletes the package; it does not edit `pyproject.toml`.
- 024 deletes `topology/builder.py`.
- 192 amends FORM prose after the target tree matches disk.

## 3. Tests, after source

| Line | Cards, in order | Repository | Waits for |
| --- | --- | --- | --- |
| G | 081, 083, 252, 254, 255, 251, 253, 082, 084, 085, 041, 042, 043, 045, 044, 046, 047, 048, 049, 086, 087, 088, 089, 090, 091, 092, 093, 094, 095, 263, 264 | substrate | F |

- 081 exports `approver` on `pause_resume_topology` before any card includes that topology with a second `input_producer(ApprovalGranted)`.
- 083, 252, 254, 255, 251, 253 rewrite alias and `baseline` tests after the src deletions they name.
- 041–049 retarget runtime tests. 044–049 use `approver` from 081, not a second approval producer.
- 086–090 follow 081. 091–095 follow 020 and 009.
- 263 rewrites the CLI resume tests to use `approver` (after 081 and 262). 264 drops `external=` from validate tests.

## 4. UI import-linter, after kernel tokens leave

| Line | Cards, in order | Repository | Waits for |
| --- | --- | --- | --- |
| H | 265 | substrate-ui | D, F |

After F, `bash scripts/release/install-local-substrate.sh` installs the sibling kernel in the UI worktree.

## What holds for every line

- After a merge that changes substrate, `bash scripts/release/install-local-substrate.sh` installs it in the app's worktree.
- After each merge the linter, the type check, the import contracts, the structure test and the tests of what changed run on the merged code.
- A line long enough to fill one builder's context is taken by several builders, one after another, each from where the last one committed.
- Unused numbers stay unused: 025–040, 051–080, 096–130, 138–160, 166–190, 203–220, 229–250, 256–260.

## At the close

Pass 6 is not merged to `main`. The live branch is `origin/refactor/pass-6`. G1 is after Architect P2 and the build.
