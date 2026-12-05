# Sprint 520 — `cli.py` becomes a `cli/` package (stage 12)

```yaml
---
id: 520
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization)
pass_kind: architecture
depends_on: [519]
plan: SEQUENCE :247 ("`cli.py` becomes a package"); design r4 §"`cli.py`" ("a `cli/` package with one module per command group")
cross_repo: substrate only
hard_rule_6_exception: YES — a 1,923-line file splits into one module per command group; one concept (repackage), one atomic card. Same precedent as cards 495, 500, 512, 513, 516, 519.
---
```

## Context the builder reads first

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. `process/WORKING_AGREEMENT.md`.

## Scope

`src/substrate/cli.py` is 1,923 lines of click commands. Design r4 names 4 groups (`cli/run.py`, `cli/inspect.py`, `cli/session.py`, `cli/bundle.py`) but the file has more: top-level commands, topology subcommands, demo subcommands, bundle subcommands, session subcommands, chat REPL, daemon lifecycle, install. Convert into a `cli/` package whose `__init__.py` holds the click `main` group and imports every command module to register.

**Create `src/substrate/cli/` package** and migrate `cli.py`'s content into submodules. Chosen grouping (read `cli.py` IN FULL before you begin; adjust group boundaries only when the existing file's own section comments say a different split):

- `cli/__init__.py` — exports `main` (the click group entry point), has the SPDX header, and imports every submodule so click registers each `@main.command` decorator. One compact file.
- `cli/_common.py` — shared helpers: `_load_topology`, `_load_attr`, `_failure_summary`, `_producer_label`, `_format_event_line`, `_resolve_version`, `_config_path_default`, `_load_config`, `_defaults`.
- `cli/run.py` — `run` command plus `_resolve_version` consumers if specific to run.
- `cli/tail.py` — `tail` command.
- `cli/inspect.py` — `inspect` command.
- `cli/narrate.py` — `narrate` command.
- `cli/language.py` — `language` command.
- `cli/handoff.py` — `handoff` command.
- `cli/replay.py` — `replay` command.
- `cli/validate.py` — `validate` command.
- `cli/stats.py` — `stats` command.
- `cli/conformance.py` — `conformance` command.
- `cli/resume.py` — `resume` command.
- `cli/score.py` — `score` command.
- `cli/topology.py` — `topology` group + `topology_list`.
- `cli/demo.py` — `demo` group + `demo_replay` + `demo_run`.
- `cli/session.py` — `session` group + `session_ls`, `session_end`, `session_rm`, `session_set_name`, helper `_resolve_session`.
- `cli/bundle.py` — `bundle` group + `bundle_create`, `bundle_ls`, `bundle_show`, `bundle_edit`, helpers `_bundles_root_cli`, `_run_bundle_wizard`, `_write_rendered_bundle`.
- `cli/chat.py` — `chat` command + REPL helpers `_render_stream_line`, `_sse_stream`, `_slash_route`, `_repl`, `_readline_with_interrupt`.
- `cli/daemon.py` — `daemon` command + helpers `_daemon_server_path`, `_double_fork_daemon`, `_ensure_daemon_running`.
- `cli/install.py` — `install_command` + helpers `_installed_script`, `_profiles`.

Each submodule imports `main` from `.` (the package __init__) and attaches its commands. Shared helpers come from `cli/_common.py` via relative import. Submodules MAY import `substrate.api` and `substrate.app` only (same facades-only rule as today). They MAY NOT import anything `cli.py` is currently forbidden from importing.

**Delete the old file:** `git mv src/substrate/cli.py src/substrate/cli/__init__.py` is NOT possible (can't `git mv` a file to a path inside a new directory with the same basename `cli`). Use `git rm src/substrate/cli.py` AFTER the new `cli/` package exists. Hard rule 12 is preserved because the content moved: git detects the rename across files when similarity is high. Verify with `git log --follow` after the commit shows the move from `cli.py` to `cli/__init__.py` (or whichever submodule holds the moved text).

Per card 517 precedent (bundled.py → __init__.py was a merge, not a pure rename, and the project accepted that pattern), the card accepts `git rm cli.py` once every line of it lives in `cli/*.py`. If you are uncomfortable, leave `cli.py` as a one-line shim `from substrate.cli import main  # noqa: F401` — but that creates a name collision with the `cli/` package, which is why Python's package resolution rules prefer the package over the module when both exist. STOP and report if the package resolution fails; do NOT work around by renaming the package.

**Update `pyproject.toml`'s entry point:** line 70 `substrate = "substrate.cli:main"` stays — `substrate.cli` now resolves to the package; `main` lives in `cli/__init__.py`.

**Update the AST test** `tests/test_cli.py::test_cli_imports_only_substrate_api`. Read it IN FULL. It likely inspects `substrate.cli` as a single module; adjust to walk every `cli/*.py` submodule and assert each imports only `substrate.api` and `substrate.app` (the two facades) + stdlib + `click`/`rich`/other third-party pins. The forbidden-modules list in `pyproject.toml` (lines 189–194) stays as it is — it covers `substrate.cli` which now means the package root; indirect imports through submodules are already permitted by the contract's `allow_indirect_imports = true`.

**Update the test's own import** at `tests/test_cli.py:19` — `from substrate.cli import (…)` — adjust to pull the names from wherever they now live (likely `_common.py` and `__init__.py`).

**Live-grep for other consumers of `substrate.cli`.** Tests may import specific helpers from `substrate.cli` directly (`from substrate.cli import _render_stream_line`, etc.). Each such import repoints to its new submodule (`from substrate.cli.chat import _render_stream_line`). Live-grep: `grep -rnE 'from substrate\.cli import|substrate\.cli\.\w' src/ tests/ scripts/`.

**DO NOT TOUCH:**
- `src/substrate/_daemon.py` — stays at the root; r4's intent to move it into `cli/` requires `app.py` to be reshaped first (app currently imports `_daemon`, and app sits below cli in the layers contract).
- `src/substrate/interpreter.py` — same reason; stays at the root.
- `src/substrate/api.py` or `src/substrate/app.py` — out of scope.
- The `pyproject.toml` cli `forbidden_modules` list — stays as is.
- `tests/substrate_ui_boundary_names.py` — no boundary pin references `substrate.cli.X` (confirm by grep).

## Invariant

After your changes:
- `test -d src/substrate/cli && test -f src/substrate/cli/__init__.py && test ! -e src/substrate/cli.py`.
- `python -c "import substrate.cli; assert callable(substrate.cli.main); print('cli ok')"` prints `cli ok`.
- `substrate --version` works from the installed CLI (via the package venv entry point).
- `grep -rnE 'from substrate\.cli import|substrate\.cli\.\w' src/ tests/ scripts/` returns only references to names that resolve inside the new package (no `substrate.cli._X` where `_X` no longer exists).
- `lint-imports` passes with 3 kept, 0 broken.
- Every record on disk byte-identical.

## Command exit codes (all 0, `PYTHONPATH="$PWD/src"`)

- `python -c "import substrate.cli; assert callable(substrate.cli.main); print('cli ok')"`.
- `.venv/bin/substrate --version` — prints a version string, exit 0.
- `python -m pytest tests/test_cli.py tests/test_cli_signals_220.py tests/test_cli_slash_221.py tests/test_cli_session_subverbs_222.py tests/test_cli_chat_218.py tests/test_cli_repl_219.py tests/test_golden_master_18_360.py -q`.
- `python -m pytest -m "not realmodel" -q` — 0 failures.
- `substrate conformance --no-perf` — 15/0/1/1.
- `python -m mypy` — 0 errors.
- `lint-imports` — 3 kept, 0 broken.
- `ruff check .` and `ruff format --check .`.

## Done

`substrate.cli` is a package; every top-level and sub-group command resolves through it; the AST test confirms every submodule imports only the facades; the entry point works; all gates green.

## Notes

- Commit exactly once with message `cli: convert cli.py into a cli/ package with one module per command group (sprint 520, stage 12)`. No attribution footer. Do NOT push.
- Your `idle_notification` is a HARD return. Commit before returning; every gate exit 0 before returning; never report "running in background" and yield.
- The Hand-author log in `process/WORKING_AGREEMENT.md` gains one line naming this card as a hard-rule-6 atomic exception.
- If `click`'s command discovery fails at `substrate --version` (because a submodule's `@main.command` decorator didn't execute), check that `cli/__init__.py` imports every submodule — that's how the decorators run. Do NOT use lazy imports.

## Supervisor report shape

One paragraph: commit SHA; the `cli ok` one-liner output and the `substrate --version` output; the gate tally; the exact list of submodules under `cli/`; any file touched beyond the card's list with its reason.
