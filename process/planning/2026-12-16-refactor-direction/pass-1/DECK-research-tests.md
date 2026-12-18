# Deck: research-tests (cards 411–440)

The 51 Python files of `research/tests`, on branch `pass1-run2`. 25 cards, 411–435, cover 46 files; 5 files meet the form. Numbers 436–440 are unused.

## Concerns of the pass that reach this group

- No empty files: an `__init__.py` outside `src/substrate` that holds only a header is removed (form, "Docstrings").
- Every module opens with one plain sentence and no history (form, "Docstrings").
- Imports of `substrate._support` and of error classes go to the form's homes (form, "Errors", "Imports of `_support` outside the library").

## Searches

Read at `049546fe`; the error-import search was run at `bdc68750`, after the brief gained that rule. No file under `research/tests` changed between the two.

| Search | Result |
| --- | --- |
| `git ls-files research/tests` | 53 files: 51 Python, `coding_references.toml`, `name_map_swebench_repair_384.json` |
| `git grep -nE '_support\|cli\._common' -- research/tests` | no import; two test names contain the letters `_support` |
| `git grep -nwE '<the 30 error classes of the form>' -- research/tests` | one line, `test_log_projection_oracle_producer_failed.py:136`, where `ProviderRateLimited` is text inside a string; no import |
| `ast.get_docstring` on each file | 4 `__init__.py` and 3 modules with none; 40 with more than one sentence or with history; 4 with one line and no history |
| `ruff check --config ruff-form.toml research/tests` | `D104` on the 4 `__init__.py`; `D100` on `case_results.py`, `test_assay_report_arm_fields.py`, `test_assay_report_unpublishable.py` |
| `ruff check research/tests`; `ruff format --check research/tests` | pass; 51 files formatted |
| `git grep -nE 'research\.tests\|case_results'` outside `process/` | `case_results` is imported by the three report tests |

`pytest research/tests -m "not realmodel and not swebench_harness"`: 372 passed, 1 skipped, 5 deselected, 11 min 46 s, with other test runs on the machine. The skip is `test_constants_verify_against_installed_swebench`, because `swebench` is not installed. That run used pytest's default import mode. With `--import-mode=importlib` and `pythonpath = ["."]` in `pyproject.toml`, all 378 tests are collected, and `research/tests/swebench` with the oracle test and the three report tests gives 200 passed, 1 skipped, 3 deselected; the skip is the same one.

## Files

Paths are under `research/tests/`.

| File | Card |
| --- | --- |
| `__init__.py` | 435, removed |
| `conftest.py` | meets the form |
| `assay/__init__.py` | 411, removed |
| `assay/case_results.py` | 413 |
| `assay/test_agency.py` | 414 |
| `assay/test_assay_cells.py` | 415 |
| `assay/test_assay_coding.py` | 415 |
| `assay/test_assay_control_plane.py` | 416 |
| `assay/test_assay_grader_error_and_qualifiers.py` | 416 |
| `assay/test_assay_oracle.py` | 417 |
| `assay/test_assay_preregistration.py` | 417 |
| `assay/test_assay_realmodel.py` | 418 |
| `assay/test_assay_report_arm_fields.py` | 418 |
| `assay/test_assay_report_reproduction.py` | 419 |
| `assay/test_assay_report_unpublishable.py` | 413 |
| `assay/test_assay_stats.py` | 414 |
| `assay/test_coding_problems.py` | meets the form |
| `assay/test_run_suite_with_salvage.py` | 420 |
| `swebench/__init__.py` | 412, removed |
| `swebench/solver/__init__.py` | 412, removed |
| `swebench/solver/test_bundled_swebench_repair.py` | 421 |
| `swebench/solver/test_container_events.py` | 422 |
| `swebench/solver/test_swebench_applier.py` | 423 |
| `swebench/solver/test_swebench_firewall_parser.py` | 423 |
| `swebench/solver/test_swebench_localize.py` | 424 |
| `swebench/solver/test_swebench_repair.py` | 424 |
| `swebench/solver/test_swebench_repair_declared_384.py` | 421 |
| `swebench/solver/test_swebench_repair_topology_dual_mode.py` | 425 |
| `swebench/solver/test_swebench_select_docker.py` | 422 |
| `swebench/solver/test_swebench_select_exec.py` | meets the form |
| `swebench/solver/test_swebench_select_regression.py` | 426 |
| `swebench/solver/test_swebench_solver.py` | 425 |
| `swebench/test_assay_swebench.py` | 427 |
| `swebench/test_assay_swebench_agent.py` | meets the form |
| `swebench/test_assay_swebench_harness_binding.py` | 427 |
| `swebench/test_assay_swebench_host.py` | 428 |
| `swebench/test_assay_swebench_matrix.py` | meets the form |
| `swebench/test_assay_swebench_suite.py` | 428 |
| `swebench/test_assay_swebench_workspace.py` | 426 |
| `swebench/test_confirmatory_runner_exception_scope.py` | 420 |
| `swebench/test_container_solve_and_grade_arm.py` | 429 |
| `swebench/test_container_solve_and_grade_arm_e2e.py` | 429 |
| `swebench/test_container_workspace_quoting.py` | 430 |
| `swebench/test_grade_producer.py` | 430 |
| `swebench/test_harness_events.py` | 431 |
| `swebench/test_image_pull_events.py` | 431 |
| `swebench/test_log_projection_oracle_producer_failed.py` | 432 |
| `swebench/test_per_cell_timeout.py` | 432 |
| `swebench/test_repo_clone_events.py` | 433 |
| `swebench/test_solve_and_grade_arm_and_suite.py` | 433 |
| `swebench/test_solve_and_grade_topology.py` | 434 |

Five files meet the form. On each, the docstring's first line ends in a full stop, `ruff check --config ruff-form.toml` passes, and the structure test's `HISTORY` pattern finds nothing. `test_coding_problems.py` has more text below its first sentence, which the brief allows since `78ed3f9a`. The first line of the other four is a noun phrase, such as "Fixtures and collection rules for the research tests.", which `D400` accepts. `test_assay_stats.py` also has a whole first line, but its docstring cites "the external review", so card 414 changes it.

## Removing `research/tests/__init__.py`

Card 435 removes it. `pyproject.toml` sets `--import-mode=importlib`, so pytest inserts no test folder into `sys.path`, and `pythonpath = ["."]`, which supplies the repository root. `import swebench` therefore cannot find `research/tests/swebench/`, and `tests` means the repository's `tests/`. The card checks that `test_constants_verify_against_installed_swebench` is still skipped where the harness is not installed. The harness-binding test's code does not change.

## Cross-package

Card 393 removes `research/__init__.py` after cards 411, 412 and 435.

## Prerequisites

Card 435 runs after 411 and 412, which assert that `research/tests/__init__.py` still exists, and needs the two pytest settings on the branch it runs on. The other 24 cards depend on no card and may run in any order. No card depends on `core`: none changes an import.
