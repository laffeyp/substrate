# Analysis tooling and a green CI for substrate — plan

*2026-12-04, round 1. Source: `../../../../substrate-ui/process/planning/2026-12-02-substrate-ui-refactor/RESEARCH-2026-12-03-standard-analysis-tooling.md` ("Standard analysis tooling: what substrate and substrate-ui run, and the ten they do not"), applied to substrate. The same work for substrate-ui: `../../../../substrate-ui/process/planning/2026-12-03-analysis-tooling/PLAN-2026-12-03-analysis-tooling-r2.md` and its summary, `SUMMARY-2026-12-04-analysis-tooling.md` in that folder. Method: `../../../../sdd-kit-3/AGENTS.md`. Each card below becomes a sprint card in `process/sprints/` under the next free number, from the kit's `templates/SPRINT_CARD.md` with every section kept (`process/WORKING_AGREEMENT.md` "Documents").*

## Goal

Every check in the source document that applies to substrate runs automatically, from one list: the fast checks in the commit hook and in GitHub Actions, the slower ones in Actions alone, mutation testing from one script run by hand. Hosted CI passes, so those checks run on every push.

## Scope

The plan installs, configures and wires tools in substrate. It changes no file in `../substrate-ui`. It does not read the code to judge it. Each measuring tool lands with a baseline of what it reports on the day it lands; the gate fails only on a change that makes the count worse. Fixing what a baseline lists is refactor work, mostly stage 13 (code style) of `../substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md`, which can take its worklist from these baselines.

Baselines are kept per finding and keyed by file path and name. A card that moves code carries the moved code's baseline entries to the new paths in the same commit, and no baseline's total rises. Re-running a tool's "suppress everything" command is not a way to carry entries.

Every card that lands a gate proves the gate can fail: it plants the regression the card names, runs the gate, records the refusal in its Signal Report, and reverts the plant.

Every card opens with a **Verify first** line: the first-party documentation for the pinned version, read before writing any configuration.

## Done when

- `gh run list -L 1` in substrate reads `completed success` for a push that includes every card below.
- `.githooks/pre-commit` runs its checks from `.pre-commit-config.yaml`, and CI runs that list too, so every hook check also runs in CI. The slower checks run in CI alone.
- The checks that run: ruff (defaults plus `BLE` and `S`), ruff format, mypy `--strict`, the three import-linter contracts, the BLE001-rationale gate, the status-literal gate, pytest under an empty `HOME`, `substrate conformance --no-perf`, the `_deprecated/` guard (all present today); plus ShellCheck, gitleaks, a complexity limit, branch coverage with a floor, coverage of changed lines, duplicate-code detection, dead-code detection, a dependency audit of `uv.lock`, Dependabot, CodeQL, and GitHub secret scanning with push protection.
- `scripts/mutate_changed.sh` runs mutmut over the files changed against `origin/main`.
- The runbook (`RUNBOOK-2026-11-20-substrate-r4.md`) names every check, where it runs, its baseline and its local command.

## Where substrate starts

Read on 2026-12-04 from `.github/workflows/ci.yml`, `.githooks/pre-commit`, `pyproject.toml`, `.gitignore`, `scripts/ci_local.sh` and `gh run list`.

- `main` is at `727acdb6` (sprint 514) and level with GitHub. Stage 12 (module organization) is moving modules; stage 13 (code style) follows it.
- Hosted CI fails on every push. The latest finished run, `47277188435`, fails in all six jobs at test collection: `tests/test_language_measures_304.py` reads `tests/fixtures/language/substrate-text-1.json`, and `.gitignore` line 39 (`substrate-*.json`) keeps that file out of every commit. The file exists on this machine. It was "written … by hand from the spec, before any code (sprint 302)", so it is not machine data and can be committed.
- `scripts/ci_local.sh` calls itself the default gate under an Architect ruling of 2026-07-22 that hosted Actions was "unavailable (minutes exhausted)". `laffeyp/substrate` is public now, and hosted runs complete (they fail on the fixture, not on minutes).
- CI is one job over a matrix, ubuntu and macOS × Python 3.12, 3.13, 3.14. It installs with `uv venv` and `uv pip install -e ".[dev]"`, which resolves from `pyproject.toml` rather than `uv.lock`; `mypy` and `coverage` are unpinned there, so CI runs the newest releases while local runs use the locked ones. The workflow sets no `permissions`.
- CI runs ruff, ruff format and mypy, then `bash .githooks/pre-commit` (which runs ruff, format, the BLE001 gate, mypy, lint-imports and the status-literal gate again), pytest under an empty `HOME`, lint-imports, conformance, and the `_deprecated/` guard. The hook and CI already share one script.
- The hook does not run pytest, so a test that depends on an ignored file passes the hook and fails CI.
- `coverage` and `hypothesis` are in the `dev` extras; nothing runs coverage. No `.pre-commit-config.yaml`, no `.github/dependabot.yml`, no complexity, duplicate, dead-code or dependency-audit step, no secret scanner.
- Python only: 173 files and 43,658 lines under `src/substrate/`, 320 test files, about 40 scripts in `scripts/`. No Node.
- Six shell files: `scripts/check_deprecated_preserved.sh`, `scripts/check_status_literals.sh`, `scripts/ci_local.sh`, `scripts/ci_local_ubuntu.sh`, `demo.sh`, `.githooks/pre-commit`.

## Wave A — CI green

**A1. The fixture is committed.** Files: `.gitignore`, `tests/fixtures/language/substrate-text-1.json`.
- `.gitignore` keeps `substrate-*.json` and adds the negation `!tests/fixtures/language/substrate-text-1.json`; the fixture is committed.
- Verify first: git's documentation for `.gitignore` negation and how it interacts with a parent pattern.
- Done: `git check-ignore` no longer matches the file; `git ls-files` lists it; a check of the tree for other files the tests read that git ignores finds none, or each is named.

**A2. CI installs the locked environment.** File: `.github/workflows/ci.yml`.
- The install step becomes `uv sync --locked --extra dev --python ${{ matrix.python }}`; the workflow gains `permissions: contents: read`.
- Verify first: uv's documentation for `uv sync --locked`, `--extra`, `--python`, and that a later `uv run` keeps the extras.
- Done: each job's log shows the mypy version `uv.lock` names.

**A3. The whole local gate on a fresh checkout.** Run `scripts/ci_local.sh` in a `git worktree` of `HEAD`, which holds committed files only. Each failure becomes its own card, fixed at its cause.
- Done: it exits 0 there.

**A4. Push and the hosted run.** Pushing is the Architect's act. Watch the six jobs to conclusion; a failure seen only on GitHub becomes its own card.
- Done: `gh run list -L 1` reads `completed success`.

## Wave B — one list of checks

**B1. `.pre-commit-config.yaml`.** Files: `.pre-commit-config.yaml`, `.githooks/pre-commit`.
- Today's hook steps become `repo: local` hooks: ruff check, ruff format, the BLE001-rationale grep, mypy `--strict`, lint-imports, the status-literal gate (with substrate-ui's paths when `../substrate-ui` exists, as now). `.githooks/pre-commit` keeps `core.hooksPath` and calls `uvx pre-commit@<version> run`. The list mirrors substrate-ui's, so both repositories run their checks one way.
- Verify first: pre-commit's documentation for `repo: local`, `language: unsupported`, `pass_filenames`, `types`; its current release, pinned.
- Done: a staged file with a rationale-less `# noqa: BLE001` and a staged mypy error are each refused; `run --all-files` exits 0.

**B2. CI calls the list.** File: `.github/workflows/ci.yml`. The separate ruff, format and mypy steps and `bash .githooks/pre-commit` become one `uvx pre-commit@<version> run --all-files` step. pytest, lint-imports' separate step (now in the list), conformance and the `_deprecated/` guard stay.
- Done: the hook and CI run the same hook ids; hosted run green.

**B3. ShellCheck.** File: `.pre-commit-config.yaml`, then the shell files it flags. The six shell files above.
- Verify first: the `shellcheck-py` hook and its release tag.
- Done: a planted unquoted `$1` is refused; `--all-files` passes.

**B4. gitleaks.** Files: `.pre-commit-config.yaml`, `.github/workflows/ci.yml`.
- gitleaks's own hook definition on staged changes; a CI job of its own scanning the full history, with a redacted baseline of today's findings, each with its reason.
- Verify first: gitleaks's `.pre-commit-hooks.yaml` and README at the pinned tag.
- Done: a staged fake token is refused; the history scan passes with the baseline.

## Wave C — tighter settings on the checks that already run

**C1. A complexity limit.** Files: `scripts/check_complexity.py`, `scripts/complexity_baseline.json`, `tests/test_check_complexity.py`, one hook entry.
- Ruff `C901` at `max-complexity` 10 over `src/substrate/` and `scripts/`, compared per function (file path and qualified name) with the baseline: a new function over 10, or a baselined one that grew, fails; a stale entry fails until `--prune`. substrate-ui's `scripts/check_complexity.py` and its tests are the model.
- Verify first: ruff's `C901`, `lint.mccabe.max-complexity`, `--output-format json` for the pinned ruff 0.15.17.
- Lands after stage 12's moves, or carries entries with each move (Scope).
- Done: a planted function at complexity 11 and a baselined function raised by one branch are each refused; the tests pass.

**C2. mypy over `scripts/`.** mypy runs `--strict` on `src/substrate` only; the scripts run on Python and are not type-checked. Decide on the grounds whether `scripts/` takes mypy (non-strict, with today's errors as a per-file baseline) or stays out with its reason. File: `pyproject.toml`.
- Done: the decision and its count of errors in the Signal Report.

## Wave D — new measuring tools

**D1. Branch coverage with a floor, and coverage of changed lines.** Files: `pyproject.toml` (`[tool.coverage]`), `.github/workflows/ci.yml`.
- pytest under `coverage run --branch` in the CI job; `fail_under` at today's total, rounded down; `uvx diff-cover@<version>` at the share of changed lines the card takes from a published source (substrate-ui used 90%, Google Testing Blog, 2020). One matrix cell runs it (ubuntu, 3.14), so the floor reads one platform.
- Verify first: coverage.py's `[tool.coverage]` keys and `fail_under`; diff-cover's `--compare-branch`, `--fail-under`.
- Done: an untested function, uncommitted, fails diff-cover; the job passes on the tree.

**D2. Duplicate code.** File: `pyproject.toml` or the step's arguments.
- Pylint's `duplicate-code` check alone (`uvx pylint@<version> --disable=all --enable=duplicate-code`), as the source document names for a repository without Node, over `src/substrate/` and `scripts/`, with today's count as the baseline.
- Verify first: pylint's `duplicate-code` (R0801) and its `min-similarity-lines` option.
- Done: a planted copied block fails it; the card records the smallest copy that does.

**D3. Dead code.** Files: `scripts/check_dead_code.py`, `scripts/dead_code_baseline.json`, `vulture_whitelist.py`, tests, one hook entry.
- vulture at `--min-confidence 60` (unused functions and classes report at 60%) over `src/substrate/` and `scripts/`, compared per finding with the baseline. The kernel is a library: the whitelist names its public API (`substrate.api`, `substrate.app` and what substrate-ui's `substrate_boundary.py` imports), each with its reason, so a name unused inside the kernel but called from outside is not reported. substrate-ui's `scripts/check_dead_code.py` is the model.
- Verify first: vulture's README for the pinned release.
- Lands after stage 12's moves (Scope).
- Done: a planted unused function is refused; a stale entry fails until `--prune`.

**D4. Import-graph rules.** File: `pyproject.toml` (`[tool.importlinter]`).
- The three contracts stay. The card checks whether import-linter at the locked version offers a contract that refuses a new import cycle, and adds it with today's cycles listed, or records why not. Forbidden-edge contracts are added by the refactor card that fixes each boundary.
- Verify first: import-linter's documentation for its contract types at the version `uv.lock` pins.
- Done: a planted cycle is refused, or the card records that no contract can refuse one.

**D5. Dependency audit and Dependabot.** Files: `.github/workflows/ci.yml`, `.github/dependabot.yml`.
- A CI job of its own audits `uv.lock` against an advisory database (`pip-audit` or OSV-Scanner, which reads `uv.lock` directly; the card chooses on the grounds and says why), failing at high and above; any allowlisted advisory is named by id with its reason. Dependabot for the `uv` and `github-actions` ecosystems, weekly.
- Verify first: OSV-Scanner's and pip-audit's documentation for `uv.lock` input; GitHub's Dependabot documentation for the `uv` ecosystem.
- Done: the job runs on today's lock and its findings are each fixed or allowlisted with a reason.

**D6. Mutation testing by hand.** Files: `pyproject.toml` (`[tool.mutmut]`), `scripts/mutate_changed.sh`.
- mutmut over the Python files changed against `origin/main`, with the suite. The src layout and the existing `pyproject.toml` fit mutmut's defaults; substrate-ui's limits (a 7,376-line file mutmut cannot hold) are checked here for the kernel's largest modules.
- Verify first: mutmut's configuration keys for the pinned version.
- Done: on a change to one function, the script prints mutmut's results for it.

**D7. GitHub-side scanning.** No files. Through `gh api`, with the Architect's yes: CodeQL default setup (Python, Actions), secret scanning with push protection, Dependabot alerts and security updates.
- Done: each setting reads back enabled; the first CodeQL analysis completes, and its alerts are recorded for the code's own work.

## Wave E — the record

**E1.** The runbook names every check, where it runs (hook, CI, by hand), its baseline file and its local command, and the rule that baselines follow moved code. `process/WORKING_AGREEMENT.md` "Dependency policy" lists each new tool and its pin (each card updates it as it adds one).

## Decisions settled on the grounds

The card that applies each one records it as an `agent-resolved` decision.

- `pre-commit` with `repo: local` hooks, matching substrate-ui. Grounds: both repositories then run their checks one way; ShellCheck and gitleaks come as pinned hook repositories.
- Pylint for duplicates. Grounds: the kernel has no Node; the source document names pylint for it.
- vulture's whitelist names the public API. Grounds: the kernel is a library whose public names are called from outside it.
- Path-keyed baselines land after stage 12's moves. Grounds: stage 12 moves modules (`2026-12-03-refactor-stage12-module-org/BREAKDOWN-2026-12-03-stage12-module-organization.md`); baselines follow moved code otherwise.
- One matrix cell measures coverage. Grounds: a floor read on six platforms would vary by platform and Python version.

## One question for the Architect

The 2026-07-22 ruling makes `scripts/ci_local.sh` the default gate because hosted Actions was out of minutes. The repository is public now, and public repositories' standard runners are free; hosted runs complete. Does hosted CI become the gate again once Wave A is green, with `ci_local.sh` kept for local runs? The plan assumes yes for "Done when", and changes no runbook line about it until the answer.

## Order

A1 → A2 → A3 → A4, then B1 → B2 → B3 → B4. C2, D1, D2, D5, D6 and D7 follow in any order once B2 lands. C1 and D3 follow stage 12's last move. D4 follows stage 12's cycle breaks. Then E1.

The work runs in a separate worktree of substrate while the refactor commits to `main`, and takes `main` by merge whenever it moves. Each card is drafted to the sprint-card template, built by a fresh worker given `AGENTS.md` and the card, and graded by reading its configuration and diff, running the gate it names, and confirming the planted regression was refused.
