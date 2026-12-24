# RUNBOOK — substrate

*2026-12-24, round 9. Supersedes round 8 (`process/archive/RUNBOOK-2026-12-20-substrate-r8.md`), which named pass 6's removed `runtime/` and the specs' earlier drafts; rounds 4 to 7 are beside it; rounds 1–3 are in `process/planning/superseded/substrate-boundary-and-runbook-2026-11-09/superseded/`. Scope: `substrate/`, the Python runtime and CLI published to PyPI as `substrate-kernel`. The companion application is the sibling repository `../substrate-ui/`, with its own runbook (`RUNBOOK-2026-12-24-project-r14.md`). Where this runbook and the working agreement or the method differ, they win and this file is wrong. A wrong or stale runbook is fixed by a new round, not an edit.*

| Owner | Peter Laffey |
| --- | --- |
| Last updated | 2026-12-20 |
| Last run end to end | 2026-12-16, on this machine at `main` `c03c864a`: `ruff check`, `ruff format --check`, `mypy`, `lint-imports` and `substrate conformance --no-perf` each exited 0; the full `pytest` result is under "Known failures on the current tree". `scripts/ci_local.sh` (the three-version matrix) was not re-run this round. |
| Scope | `substrate/` only |
| Depends on | nothing in the workspace; `../substrate-ui/` consumes this library |
| Workspace | `../README.md` maps every item around this repository |
| Method | `CLAUDE.md` loads `../sdd-kit-3/AGENTS.md` |
| Package | `substrate-kernel`; `pyproject.toml` version 2.0.0, not yet published; the last published version is 1.1.2 (tag `v1.1.2`); import name `substrate` |

**What changed from the previous round.** Pass 5 of the refactor of 2026-12-16 took the packages that are not the core out of `substrate`: they stand beside it in `src/`, and the example topologies in `example_topologies/`, where each runs with `python -m example_topologies.<name>`. This round names those folders and those commands. Nothing else was run again: every date and output below is round 5's.

---

## Orientation

Read, in order, before doing anything. "Read" means the whole file unless a line says otherwise.

- **The method.** `CLAUDE.md` loads `../sdd-kit-3/AGENTS.md`. A first session reads the whole kit: `AGENTS.md`, `README.md`, `TECHNIQUES.md`, `ADDENDUMS.md`, `ADDENDUM_PROMPT.md`, `foundations/01`–`04`, `grammar/`, `templates/`, `handoffs/`, `lib/sdd.py`, `example/`, and the two `process-not-prompt` files (not `_prior-2026-10-29/`). `../sdd-kit-k2-beta/` and `../sdd-kit-4/` are experiments, not in use.
- **The records.** `README.md`, `process/WORKING_AGREEMENT.md`, the end of `process/BLACKBOARD.md`, the end of `process/KIT_DIARY.md`, `process/RESEARCH.md`. The commands that read the log:
  ```
  tail -n 80 process/BLACKBOARD.md
  grep -nE '^- \*\*[0-9-]{10} (user|agent-resolved)\*\*' process/BLACKBOARD.md
  sed -n '/^## Decisions/,/^## Built/p' process/archive/BLACKBOARD-to-2026-11-20.md
  tail -n 120 process/KIT_DIARY.md
  ```
  The BLACKBOARD is one newest-last append-only stream. The grouped decisions of its older sectioned shape are in `process/archive/BLACKBOARD-to-2026-11-20.md`.
- **The current direction.** The refactor in `process/planning/2026-12-16-refactor-direction/`. Start at its `RUNBOOK.md`, which says where the work stands and what to read; `FORM-substrate.md` beside it holds the layout. `process/planning/README.md` indexes the earlier work. The core architecture refactor of 2026-12-14 to 12-15 is closed without a code change; `process/planning/2026-12-14-core-architecture-refactor/NOTE-2026-12-16-attempt-closed-bottom-up-next.md` says why. That folder's cards (`implementation-r3/`) and grammar rounds are not execution authority.
- **The code.** `src/substrate/__init__.py` (the public names in `__all__`), the core packages `producer/`, `event/`, `bus/`, `view/`, `predicate/`, `trigger/`, `route/`, `termination/`, `topology/`, `record/`, and the modules they share (`exceptions.py`, `encoding.py`, `utils.py`). Beside the core in `src/`: `substrate_command_line/` (the CLI; `substrate_command_line:main`), `substrate_language_models/`, `substrate_tools/`, `substrate_testing/` (with `conformance/`) and `substrate_assays/`. The example topologies are in `example_topologies/`. Tests in `tests/`, one folder per package.
- **The build system.** `pyproject.toml` (dependencies, the dev extra, pytest, mypy and ruff configuration, the sdist include-list, the import-linter contracts), `scripts/ci_local.sh`, `scripts/ci_local_ubuntu.sh`.
- **The sibling repository.** `../substrate-ui/` installs this library non-editably into its own `.venv` with `scripts/release/install-local-substrate.sh` and composes its session topology from the public names. Its runbook is `../substrate-ui/RUNBOOK-2026-12-24-project-r14.md`.

## Inventory

| Surface | Path |
| --- | --- |
| The core's source | `src/substrate/` |
| The packages beside it | `src/substrate_assays/`, `src/substrate_command_line/`, `src/substrate_language_models/`, `src/substrate_testing/`, `src/substrate_tools/` |
| CLI entry | `src/substrate_command_line/` (`substrate = "substrate_command_line:main"`) |
| Public API | the names in `__all__` of `src/substrate/__init__.py`, described in `docs/api.md` |
| Example topologies | `example_topologies/` (guide `example_topologies/README.md`) |
| Tests | `tests/` |
| Scripts | `scripts/` (CI, record generation, comment and name gates, agent arena, model evaluation, the comparison of what two commits offer) |
| Specs | `docs/specs/` — latest: `kernel_spec/v17.md` (changes v15's piece count only; read with `v15.md` and `v16_reconciliation_note.md`), `product_spec/draft9.md`, `technical_spec/draft7.md`, `design_spec/draft3.md`; earlier drafts and amendments kept beside them |
| Locked vocabulary | `process/signals/current.json` (symlink to `0.8.json`; `0.1`–`0.7` kept) |
| Decision log | `process/BLACKBOARD.md` |
| Empirical log | `process/RESEARCH.md` |
| Installed CLI | `substrate` (linked into `~/.local/bin` by `substrate install`) |
| State directory | `~/.substrate/` |

## Prerequisites

- macOS or Linux, arm64 or x86-64. This machine: arm64 macOS.
- `uv` on `PATH`. This machine: uv 0.11.8.
- Python 3.12, 3.13 and 3.14 for the full matrix; `pyproject.toml` requires 3.12+. This checkout's `.venv` is Python 3.12.13.
- The locked dev environment: `uv sync --locked --extra dev`. A bare `uv run --locked` can pick another interpreter without the dev extra; `lint-imports` is then missing and pytest cannot import `substrate` (BLACKBOARD, 2026-12-14). Run commands as `uv run --locked --extra dev --python 3.12 <command>`.
- Ollama for the real-model tests. This machine: Ollama 0.40.19, API at `127.0.0.1:11434`; the `realmodel` tests self-skip when it is down.
- Docker for `scripts/ci_local_ubuntu.sh` and the SWE-bench harness test. This machine: Docker 29.4.1.
- Release only: a PyPI token for `substrate-kernel`, through `~/.pypirc` or `TWINE_USERNAME`/`TWINE_PASSWORD`, never committed.

## Pick a chapter

| Trigger | Chapter |
| --- | --- |
| First day on this repository | Orientation |
| "Does the current tree pass its gates?" | Build and test — local |
| "Release a new version to PyPI" | Build and release — PyPI |
| "Run a topology or an example" | Day-to-day development |
| "Plan a refactor" | Orientation, the current direction |
| A gate fails | Troubleshooting |

## Build and test — local

`scripts/ci_local.sh` runs the CI stack across Python 3.12, 3.13 and 3.14 in isolated environments, then the `_deprecated/`-preservation guard. Hosted GitHub Actions minutes have been exhausted since 2026-07-22; this script exiting 0 is the bar. The single-version gate, each run on 2026-12-16:

| # | Command (prefix `uv run --locked --extra dev --python 3.12`) | Exit | 2026-12-16 output |
| --- | --- | --- | --- |
| 1 | `ruff check .` | 0 | "All checks passed!" |
| 2 | `ruff format --check .` | 0 | "473 files already formatted" (ruff pinned at 0.15.17) |
| 3 | `mypy` | 0 | "Success: no issues found in 164 source files" |
| 4 | `pytest` | see "Known failures" | |
| 5 | `lint-imports` | 0 | "Contracts: 8 kept, 0 broken." |
| 6 | `substrate conformance --no-perf` | 0 | "15 passed, 0 failed, 1 deferred, 1 skipped". Check 6 (replay round-trip) is DEFERRED by product amendment A1.1; check 15 (performance floor) is SKIPPED under `--no-perf`. |

The commit hook runs the same lint, format, mypy and import checks plus the structure test (`tests/test_structure.py`) and the comment, BLE001-rationale, package-name, string-load and status-literal gates.

```
scripts/ci_local.sh            # all three Python versions; scripts/ci_local.sh 3.13 for one
SUBSTRATE_PERF_GATE=1 uv run --locked --extra dev pytest tests/substrate_testing/conformance/test_performance.py
```

The performance floor is at least 40,000 reference-shape appends per second (amendment A2.1) and at most 20% regression against the previous release tag.

What a change took away is found by comparing two commits. `uv run --locked --extra dev python scripts/compare_offers.py pass1-before-build HEAD scripts/offer_changes.toml` lists the public names, commands, options, and parts of the example topologies that are gone or renamed, and the defaults that differ, each under the line of the plan that names it, and exits 1 for any that none does.

**Rollback.** These commands write only `dist/` and caches. A bad change is reverted with `git`.

## Build and release — PyPI

```
uv build
uv run --with twine twine check dist/*
uv run --with twine twine upload dist/*   # outward-facing; needs the PyPI token
```

Before a release: set `version` in `pyproject.toml`, add the `CHANGELOG.md` entry (its top section is "Unreleased"), keep the gate stack green. The sdist include-list in `pyproject.toml` keeps `process/runs/` out; without it the sdist passed PyPI's 100 MB limit. Version 2.0.0 is set and not published; no build or upload was run this round.

**Rollback.** A PyPI release cannot be withdrawn: yank it and publish a higher one.

## Day-to-day development

```
uv sync --locked --extra dev
uv run --locked python -m example_topologies.debate --root /tmp/substrate-debate
uv run --locked python -m substrate replay /tmp/substrate-debate --level 2
uv run --locked python -m substrate narrate /tmp/substrate-debate
```

The CLI verbs, from `substrate --help` on 2026-12-16: `run`, `validate`, `inspect`, `narrate`, `tail`, `replay`, `resume`, `stats`, `conformance`, `install`. The session, chat, daemon, bundle, builder, handoff and language verbs moved to substrate-ui (`python -m command_line <verb>`, run there).

After a library edit, substrate-ui picks it up only after `bash scripts/release/install-local-substrate.sh` in `../substrate-ui/`.

## Refactoring

The rule from `process/planning/2026-12-14-core-architecture-refactor/NOTE-2026-12-16-attempt-closed-bottom-up-next.md`, grounded in the kit's hard rule 6 and techniques #17 and #43: refactor one folder at a time, starting from the leaves of the import graph; each sprint touches at most two files and preserves behavior; its tests pass and it is committed before the next starts; a folder is merged and green before the next opens. The plan of 2026-12-16 covers the whole tree one pass at a time, and no script composes cards. The target-shape files in that folder's `final-state-r3/` (`API.py.txt`, the `*-MOVES.tsv` tables, `TREE.md`) may be read as reference.

## Known failures on the current tree (checked 2026-12-16)

None among gates 1, 2, 3, 5 and 6. Check 6 DEFERRED and check 15 SKIPPED are by design. Full `pytest` (`uv run --locked --extra dev --python 3.12 pytest -q`) with Ollama up: 1481 passed, 8 skipped, exit 0, in 7m53s. The skips are opt-in tiers that name themselves, among them the SWE-bench Docker tier (`SWEBENCH_HARNESS_ENABLE=1`).

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| `lint-imports` not found, or pytest cannot import `substrate` | `uv run` chose an interpreter without the dev extra | `uv run --locked --extra dev --python 3.12 ...` |
| `ruff format --check` reports files | A ruff other than 0.15.17 | `uv sync --locked --extra dev`; `uv run --locked ruff format .`; commit |
| A test wedges | A never-quiescent writer or self-feeding trigger | The 30-second per-test timeout fails it; read the trigger or termination policy it names |
| `realmodel` tests all skip | Ollama is down | Start Ollama; `curl -s http://127.0.0.1:11434/api/version` |
| `swebench_harness` skips or is slow | `swebench` missing, Docker down, or an emulated x86 pull | `uv sync --extra swebench`; start Docker; allow 10+ minutes |
| A commit is refused by "no comment below the top of a file" | A comment past the file's opening description | Remove it; the file opens with one description and holds no other comment (`process/WORKING_AGREEMENT.md`) |

## Escalation

The questions only the owner answers are the closed list in `../sdd-kit-3/AGENTS.md` "Questions only the user can answer": intent the artifacts lack; money, accounts, credentials; outward-facing or irreversible acts (a PyPI upload, a push); risk only the owner can accept; physical-world observation; contradictions in the owner's instructions. The project adds `spec_ambiguity` and `conformance_unmapped` (`process/WORKING_AGREEMENT.md`).

## Conventions

- **The vocabulary.** Producer, Bus, View, Predicate, Trigger, Route, TerminationPolicy, Topology, with Event as the envelope. No anthropomorphic synonyms and no reframes ("workflow", "step", "task" for substrate's own concepts).
- **Structured output with sequence numbers.** No emoji.
- **Append-only logs.** `process/BLACKBOARD.md`, `process/RESEARCH.md`, `process/KIT_DIARY.md`.
- **Planning documents.** A new round is a new file naming what it supersedes; the old round moves to `superseded/`.
- **Comments.** A file opens with one description; no other comment.
- **No author attribution** in commits: no `Co-Authored-By: Claude` trailer, no "Generated with Claude Code" footer.

## References

The specs under `docs/specs/`; `CONTRIBUTING.md`; `scripts/ci_local.sh`; `pyproject.toml`; `../docs/runbook-guide-2026-10-30/GUIDE-2026-11-04-runbook-r2.md`.

## Session startup

```
cat CLAUDE.md                                   # loads ../sdd-kit-3/AGENTS.md
cat process/WORKING_AGREEMENT.md
tail -n 80 process/BLACKBOARD.md
grep -nE '^- \*\*[0-9-]{10} (user|agent-resolved)\*\*' process/BLACKBOARD.md
tail -n 120 process/KIT_DIARY.md
cat process/planning/README.md
cat process/planning/2026-12-14-core-architecture-refactor/NOTE-2026-12-16-attempt-closed-bottom-up-next.md
cat process/signals/current.json
ls process/sprints/ | tail -5
```
