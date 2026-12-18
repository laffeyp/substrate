# Deck: research (64 files), cards 366–394

Source: branch `pass1-run2` at `78ed3f9a`. The group is `git ls-files 'research/*.py'` without `research/tests/`. Block 366–410; 392 and 395–410 are unused.

## Concerns of pass 1, and what the group holds

| Concern | Found |
| --- | --- |
| Imports of `substrate._support` | none |
| Error classes imported from a module other than their home | two files: `swebench/confirmatory.py:31` (`ProviderRateLimited` from `substrate.models.rate_limit`) and `swebench/batch_grade.py:33` (`RecordGapError`, `RecordIncompleteError` from `substrate`) |
| Empty `__init__.py` outside `src/substrate` | one, `research/__init__.py` (licence lines only); the three others hold imports and `__all__`, or imports and a function |
| Module docstring: one plain sentence, no history | 51 files to change: 50 whose first line is not one whole sentence, or whose text holds history or is no longer true, and `research/swebench/confirmatory.py`, which has none. 17 of them are in `research/scripts/`: 16 keep their usage below the sentence, and one is deleted (next row) |
| Code nobody uses (rule 11) | `scripts/assay_repair_topology_verify.py`: it stops on its first instance, and no code, test or current document in substrate names it |
| Errors, constants, helpers at the form's home | not applied: the form's target tree covers `src/substrate` only |
| Imports inside functions | not applied: `ruff-form.toml` ignores `PLC0415` under `research/` |

## Searches

- `git ls-files 'research/*.py' | grep -v '^research/tests/'`: 64 files.
- `git grep -nE '_support' -- research ':!research/tests'`: no line.
- An `ast` scan of every import and every name in the group for the 30 error classes of the form's "Errors": the two imports above, used at `confirmatory.py:47` and `batch_grade.py:56`, and no other.
- An `ast` scan printing each module's docstring and its match against `HISTORY` of `tests/test_structure.py`. Each docstring was then read: 12 meet the rule as they stand, 50 do not, 2 files have none. The reading also looked for history in plain words, which the pattern does not catch: "the builder's plan" in `scripts/power_sim.py` (382) and "the next step" in `swebench/host.py` (383).
- `grep -rnE 'environ|getenv'` over `research/scripts`, `research/swebench`, `research/assay` and `src/substrate/models/ollama`: the variables each script reads, itself or through a module it calls. The usage in cards 384–391 is written from these lines.
- `git grep -n assay_repair_topology_verify` in both repositories: in substrate, the script itself and files under `process/`; in substrate-ui, old planning files and `scripts/baselines/names.json:594`. `git grep -lw` for each name the script imports: every one has another user.
- `ruff check --config ruff-form.toml research`: in this group, `D104` on `research/__init__.py`, `D400` on `assay/preregistration.py`, `D100` on `swebench/confirmatory.py`.
- `git grep -n '__doc__' -- research`: `scripts/agency_assay.py:180` and `scripts/assay_watchdog.py:118`, both the description `argparse` prints.
- `git grep -nE '__file__|read_text\(\)' -- research/tests`: tests that read the source of `assay/run.py`, `swebench/harness.py`, `swebench/solver/docker_test_runner.py` and `scripts/assay_swebench_confirmatory.py`. Cards 368, 378, 375 and 389 run them. Three read the last: `test_image_pull_events.py`, `test_confirmatory_runner_exception_scope.py` and `test_per_cell_timeout.py`.

## Cards

All are `finish` cards. Three have prerequisites: 377 needs 171 and 173; 394 needs 004 and 005, which create `src/substrate/exceptions.py` and `src/substrate/record/exceptions.py`; 393 needs 411, 412 and 435, which removes `research/tests/__init__.py`.

| Card | Slug | Files |
| --- | --- | --- |
| 366 | research-assay-faces | `assay/__init__.py`, `assay/coding_problems/__init__.py` |
| 367 | research-oracle-suite | `assay/oracle.py`, `assay/suite.py` |
| 368 | research-run-control-check | `assay/run.py`, `assay/control_check.py` |
| 369 | research-report-statistics | `assay/report.py`, `assay/statistics.py` |
| 370 | research-cells-preregistration | `assay/cells.py`, `assay/preregistration.py` |
| 371 | research-agency-coding | `assay/agency.py`, `assay/coding.py` |
| 372 | research-solver-face-records | `swebench/solver/__init__.py`, `swebench/solver/records.py` |
| 373 | research-applier-repair | `swebench/solver/applier.py`, `swebench/solver/repair.py` |
| 374 | research-localize-firewall | `swebench/solver/localize.py`, `swebench/solver/firewall.py` |
| 375 | research-docker-runner-regression | `swebench/solver/docker_test_runner.py`, `swebench/solver/select_regression.py` |
| 376 | research-assemble-ci-configuration | `swebench/solver/assemble.py`, `swebench/solver/ci_configuration.py` |
| 377 | research-swebench-errors-confirmatory | `swebench/errors.py`, `swebench/confirmatory.py` |
| 378 | research-predictions-harness | `swebench/predictions.py`, `swebench/harness.py` |
| 379 | research-grade-producer-topology | `swebench/grade_producer.py`, `swebench/solve_and_grade.py` |
| 380 | research-swebench-suite-workspace | `swebench/suite.py`, `swebench/workspace.py` |
| 381 | research-container-agent | `swebench/container.py`, `swebench/container_agent.py` |
| 382 | research-scripts-power-sim | `scripts/power_sim.py` |
| 383 | research-matrix | `swebench/matrix.py`, `swebench/host.py` |
| 384 | research-scripts-agency-bench | `scripts/agency_assay.py`, `scripts/bench_coding.py` |
| 385 | research-scripts-backend-runs | `scripts/assay_container_run.py`, `scripts/assay_host_run.py` |
| 386 | research-scripts-matrix-repair | `scripts/assay_matrix_run.py`; `scripts/assay_repair_topology_verify.py`, deleted |
| 387 | research-scripts-solver-runs | `scripts/assay_swebench_run.py`, `scripts/solve_instance.py` |
| 388 | research-scripts-container-smokes | `scripts/assay_container_smoke.py`, `scripts/smoke_container_arm_n5.py` |
| 389 | research-scripts-confirmatory-watchdog | `scripts/assay_swebench_confirmatory.py`, `scripts/assay_watchdog.py` |
| 390 | research-scripts-gold-patch | `scripts/assay_workspace_gate.py`, `scripts/flask_solve.py` |
| 391 | research-scripts-shim-wire-check | `scripts/smoke_shim_under_load.py`, `scripts/summarize_wire_check.py` |
| 393 | research-remove-empty-init | `research/__init__.py`, removed; runs after 411, 412 and 435 |
| 394 | research-batch-grade-errors | `swebench/batch_grade.py` |

Paths in the table are under `research/`. The 28 cards cover 53 files.

## Files that meet the form

The first line of each is one sentence, its docstring holds no history, it imports no error class from outside its home, and `ruff check --config ruff-form.toml` returns 0 on all 11.

- `research/assay/arm_measures.py`
- `research/assay/coding_problems/algorithms.py`
- `research/assay/coding_problems/lists.py`
- `research/assay/coding_problems/numbers.py`
- `research/assay/coding_problems/opening.py`
- `research/assay/coding_problems/parsing.py`
- `research/assay/coding_problems/problem.py`
- `research/assay/coding_problems/strings.py`
- `research/swebench/arms.py`
- `research/swebench/oracles.py`
- `research/swebench/solver/select_execution.py`

## Cross-package

- No card changes a file outside the group.
- Card 386 deletes a file that substrate-ui's `scripts/baselines/names.json` lists at line 594. `scripts/check_names.py` there fails on an entry whose file is gone, so the line has to go with it; a closing card removes it. No card of this deck changes substrate-ui.
- The group imports these `substrate` modules, all of which keep their paths through pass 1: `substrate`, `.cli.interpreter`, `.evaluation.assay_format`, `.models.model_call`, `.models.rate_limit`, `.models.deterministic_responder`, `.models.ollama.responder`, `.tools.tool`, `.tools.suite`, `.tools.background_tasks`, `.topologies.best_of_n` and its `contracts`, `.topologies.coding_flow` and its `gate` and `task`, `.topologies.tool_loop.events`, `.model_step` and `.topology`.

## Settlements

- **Order of card 393.** It runs after its three prerequisites although its number is lower, so the header-only `__init__.py` files go from the inner folders out. No import hazard stands behind the order: `pyproject.toml` sets `--import-mode=importlib` and `pythonpath = ["."]`, so pytest adds no test folder to `sys.path`.
- **Scripts with no test.** `py_compile` is their check. Ground: the writer's brief; the scripts call models or start containers, and `datasets` is not installed.
