# DECK: pass 1, chunk 2 — `conformance/`, `installation/`, `evaluation/`

*2026-12-17. Checklist items A, B4 and C. Written against substrate `fbddbee4` (cards 001–228 built) and substrate-ui `ca6087b5`. Card numbers 479–498. Every card was typed by the card-writing supervisor; no program wrote, laid out or filled any part of one, and no other agent was started. No source file was edited and no card was applied to any tree.*

**State: 20 cards written (479–498); 2 cards needed beyond the block are listed as rows, not written (499, 500).**

## Inventory

### Files read in full

The ten files of the chunk, at `fbddbee4`:

| File | Lines |
| --- | --- |
| `src/substrate/conformance/__init__.py` | 4 |
| `src/substrate/conformance/performance.py` | 120 |
| `src/substrate/conformance/record_checks.py` | 234 |
| `src/substrate/conformance/report.py` | 97 |
| `src/substrate/conformance/result.py` | 47 |
| `src/substrate/conformance/run_checks.py` | 306 |
| `src/substrate/evaluation/__init__.py` | 5 |
| `src/substrate/evaluation/assay_format.py` | 115 |
| `src/substrate/installation/__init__.py` | 2 |
| `src/substrate/installation/home.py` | 11 |

Files outside the chunk that a written card changes, each read in full: `pyproject.toml` (291), `research/assay/arm_measures.py` (107), `research/assay/oracle.py` (91), `research/assay/cells.py` (194), `research/assay/run.py` (255), `research/assay/report.py` (323), `research/swebench/errors.py` (51), `research/scripts/bench_coding.py` (315), `research/swebench/grade_producer.py` (104), `research/swebench/harness.py` (352), `research/swebench/oracles.py` (343), `research/tests/assay/case_results.py` (68), `research/tests/assay/test_assay_cells.py` (358), `research/tests/assay/test_assay_coding.py` (151), `research/tests/assay/test_assay_grader_error_and_qualifiers.py` (131), `research/tests/assay/test_assay_oracle.py` (81), `research/tests/assay/test_assay_report_arm_fields.py` (246), `research/tests/assay/test_assay_report_unpublishable.py` (105), `research/tests/swebench/test_assay_swebench.py` (386), `research/tests/swebench/test_grade_producer.py` (79), `research/tests/swebench/test_harness_events.py` (64), `research/tests/swebench/test_log_projection_oracle_producer_failed.py` (141), `research/tests/swebench/test_solve_and_grade_topology.py` (108).

Read in full for facts, changed by no card: `tests/conformance/test_conformance.py` (85), `tests/conformance/test_performance.py` (31). Read at one fact: `tests/library/test_composition.py:320–340` (imports `BASIC`, `CountReached` from `run_checks`); `src/substrate/cli/conformance.py:1–20` (imports `substrate.conformance.report`); `src/substrate/__init__.py:1–20` (line 11 imports `.installation.home`); `tests/agents/tools/test_bash_environment.py` at its `substrate_home` lines (13, 38, 54, 69).

Not read, because no written card changes them: `research/swebench/confirmatory.py` (397), `research/scripts/assay_swebench_confirmatory.py` (416), `research/tests/assay/test_run_suite_with_salvage.py` (401). The supervisor that writes 499 and 500 reads them in full.

Governing documents read in full: `DIRECTIONS-2026-12-16.md`, `PLAN-2026-12-16-refactor-direction-r4.md`, `PROCESS-2026-12-16-pass-to-sprint-cards-r4.md`, `../sdd-kit-3/AGENTS.md`, `../sdd-kit-3/templates/SPRINT_CARD.md`, `pass-1/CHUNKS.md`; of `DECK-chunk-1.md`, the header, "Edited under direction 25", "What the chunk looks like", "Settled", "What the next card-writing session reads first", "Cards 154–228"; cards 003 and 228 for form.

### Searches, at `fbddbee4`, from the substrate root

1. Zero-byte files and file sizes: `for f in $(git ls-files 'src/substrate/conformance/*' 'src/substrate/installation/*' 'src/substrate/evaluation/*'); do wc -c <$f; done`. Smallest: 90 bytes (`installation/__init__.py`). No zero-byte file.
2. `__init__.py` without an import and an `__all__`: `for f in src/substrate/{conformance,installation,evaluation}/__init__.py; do grep -qE '^(from|import) ' $f && grep -q '__all__' $f || echo "EMPTY-ish $f"; done`. Output: all three.
3. Module docstrings: each tracked `.py` of the chunk through `ast.get_docstring`, matched case-insensitively against `stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:|wave`. Output: `conformance/__init__.py` MATCH `§`; `performance.py` MATCH `§ § amendment`; `report.py` MATCH `§ § wave amendment amendment amendment`; `record_checks.py`, `result.py`, `run_checks.py`, `evaluation/__init__.py`, `assay_format.py`, `installation/__init__.py`, `home.py` NONE.
4. Paths named in docstrings: read by hand. `performance.py` names `test_performance.py`, which exists (`tests/conformance/test_performance.py`). No missing path.
5. Exception classes: `git grep -nE '^\s*class \w+\((\w*Error|\w*Exception)' -- src/substrate/conformance src/substrate/installation src/substrate/evaluation`. No output. All classes: `git grep -nE '^\s*class '` on the same paths prints `Status`, `CheckResult`, `ConformanceReport` (`result.py`), `CountReached`, `FailReason` (`run_checks.py`), `CellSource`, `Verdict`, `ReportFile` (`assay_format.py`). None is an exception.
6. Part code outside its home: read by hand. The check modules build Producers, Triggers, Views and Topologies from the parts' public classes; they define no part. `CountReached` and `FailReason` are event payload Structs of the checks. None.
7. PEP 8 names: read by hand. Functions and variables snake_case, classes CapWords, constants UPPER_CASE. None.
8. NOTE comments: `git grep -n 'NOTE' -- src/substrate/conformance src/substrate/installation src/substrate/evaluation`. `performance.py:29–30` (comment 15), `evaluation/__init__.py:4–5` (comment 17).
9. Importers in substrate: `git grep -nE 'substrate\.conformance|...'`, `git grep -nE 'substrate\.installation|installation\.home|from \.+installation' -- '*.py' '*.toml'`, `git grep -nE 'substrate\.evaluation|evaluation\.assay_format|from \.+evaluation' -- '*.py' '*.toml'`. `assay_format`: 25 files under `research/` (32 import lines) and `pyproject.toml` (lines 195, 237, 254, 261); nothing under `src/` or `tests/`. `installation.home`: `src/substrate/__init__.py:11`, 11 files under `tests/`, `pyproject.toml`. `conformance`: `cli/conformance.py:12`, three test files, `pyproject.toml`.
10. Importers in substrate-ui: `git grep -nE 'substrate\.(conformance|installation|evaluation)' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process'`. `substrate.installation.home`: 19 files. `substrate.evaluation.assay_format`: `substrate_boundary.py:40`, and the docstring of `tests/test_assay_report_route.py:4`. No `substrate.conformance`.
11. Attribute use of the module object: `git grep -nE 'assay_format\b[^.]|assay_format\.[a-zA-Z_]+\b' -- '*.py'`, import lines excluded. No output: nothing patches `assay_format` by attribute.
12. Baseline: `ruff check` and `ruff format --check` on the 35 files above, exit 0; `mypy` on the ten chunk files, exit 0; `lint-imports`, 8 kept; pytest on `tests/conformance`, `tests/library/test_composition.py`, `tests/agents/tools/test_bash_environment.py`, `tests/test_public_api.py`, `research/tests/assay` and six `research/tests/swebench` modules, `275 passed, 1 skipped`.

### Instances

| Id | Path:line | What is there |
| --- | --- | --- |
| E1 | `src/substrate/conformance/__init__.py:1–4` | header and docstring only, no import, no `__all__` |
| E2 | `src/substrate/installation/__init__.py:1–2` | license header only |
| E3 | `src/substrate/evaluation/__init__.py:1–5` | header and NOTE comment only |
| D1 | `src/substrate/conformance/__init__.py:3–4` | docstring cites `product §7` |
| D2 | `src/substrate/conformance/performance.py:3–27` | 25-line docstring citing `§18`, `§6`, "amendment A2", "review #5" |
| D3 | `src/substrate/conformance/report.py:3–21` | 19-line docstring citing `§7`, "CT-5", "per-wave", amendments A1 and A1.1 |
| D4 | `src/substrate/conformance/result.py` | no module docstring |
| D5 | `src/substrate/conformance/run_checks.py` | no module docstring |
| D6 | `src/substrate/conformance/record_checks.py` | no module docstring |
| D7 | `src/substrate/installation/home.py` | no module docstring |
| D8 | `src/substrate/evaluation/assay_format.py` | no module docstring |
| N1 | `src/substrate/conformance/performance.py:29–30` | NOTE comment 15 |
| N2 | `src/substrate/evaluation/__init__.py:4–5` | NOTE comment 17 |
| P1 | `src/substrate/evaluation/` | a folder holding one module, named "evaluation" (comment 17: "why is this called evaluation") |
| R1 | `pyproject.toml:195,237,254,261` | import-linter contracts name `substrate.evaluation.assay_format` |
| I1–I25 | the 25 `research/` importers (rows below) | `from substrate.evaluation.assay_format import …` |

The `research/` importers, by card: I1 `research/assay/arm_measures.py:13`, I2 `research/assay/oracle.py:12`, I3 `research/assay/cells.py:19`, I4 `research/assay/run.py:19`, I5 `research/assay/report.py:21,183`, I6 `research/swebench/errors.py:7`, I7 `research/scripts/bench_coding.py:45,141`, I8 `research/swebench/grade_producer.py:16`, I9 `research/swebench/harness.py:27`, I10 `research/swebench/oracles.py:13`, I11 `research/tests/assay/case_results.py:6`, I12 `research/tests/assay/test_assay_cells.py:20`, I13 `research/tests/assay/test_assay_coding.py:59`, I14 `research/tests/assay/test_assay_grader_error_and_qualifiers.py:23`, I15 `research/tests/assay/test_assay_oracle.py:14`, I16 `research/tests/assay/test_assay_report_arm_fields.py:9`, I17 `research/tests/assay/test_assay_report_unpublishable.py:6`, I18 `research/tests/swebench/test_assay_swebench.py:10`, I19 `research/tests/swebench/test_grade_producer.py:37`, I20 `research/tests/swebench/test_harness_events.py:25`, I21 `research/tests/swebench/test_log_projection_oracle_producer_failed.py:8,10`, I22 `research/tests/swebench/test_solve_and_grade_topology.py:52,73,95`, I23 `research/swebench/confirmatory.py:15`, I24 `research/scripts/assay_swebench_confirmatory.py:22`, I25 `research/tests/assay/test_run_suite_with_salvage.py:16`.

No instance of: zero-byte file, exception class outside an exceptions module, part code outside its home, name against PEP 8, docstring naming a missing path.

### Order

Leaves first. The three package statements and six descriptions touch no importer and can run in any order. `assay_format` has no importer under `src/`, so it moves first (485); its package statement (486), the contracts (487) and the 25 importers (488–500) follow, each needing only 485.

## The cards, in order

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 479 | conformance-package-states-its-parts | package statement | `src/substrate/conformance/__init__.py` | none |
| 480 | performance-probe-docstring | docstring, NOTE | `src/substrate/conformance/performance.py` | none |
| 481 | conformance-report-and-result-docstrings | docstring | `conformance/report.py`, `conformance/result.py` | none |
| 482 | conformance-check-modules-docstrings | docstring | `conformance/run_checks.py`, `conformance/record_checks.py` | none |
| 483 | installation-package-states-its-parts | package statement | `src/substrate/installation/__init__.py` | none |
| 484 | installation-home-docstring | docstring | `src/substrate/installation/home.py` | none |
| 485 | assay-format-module | move | `src/substrate/assay_format.py` (new), `src/substrate/evaluation/assay_format.py` | none |
| 486 | evaluation-package-states-its-parts | package statement, NOTE | `src/substrate/evaluation/__init__.py` | 485 |
| 487 | import-contracts-name-assay-format | retarget | `pyproject.toml` | 485 |
| 488 | retarget-arm-measures-and-oracle | retarget | `research/assay/arm_measures.py`, `research/assay/oracle.py` | 485 |
| 489 | retarget-cells-and-run | retarget | `research/assay/cells.py`, `research/assay/run.py` | 485 |
| 490 | retarget-report-and-errors | retarget | `research/assay/report.py`, `research/swebench/errors.py` | 485 |
| 491 | retarget-bench-coding-and-grade-producer | retarget | `research/scripts/bench_coding.py`, `research/swebench/grade_producer.py` | 485 |
| 492 | retarget-harness-and-oracles | retarget | `research/swebench/harness.py`, `research/swebench/oracles.py` | 485 |
| 493 | retarget-case-results-and-assay-cells-test | retarget | `research/tests/assay/case_results.py`, `research/tests/assay/test_assay_cells.py` | 485 |
| 494 | retarget-assay-coding-and-qualifiers-tests | retarget | `research/tests/assay/test_assay_coding.py`, `research/tests/assay/test_assay_grader_error_and_qualifiers.py` | 485 |
| 495 | retarget-assay-oracle-and-arm-fields-tests | retarget | `research/tests/assay/test_assay_oracle.py`, `research/tests/assay/test_assay_report_arm_fields.py` | 485 |
| 496 | retarget-unpublishable-and-assay-swebench-tests | retarget | `research/tests/assay/test_assay_report_unpublishable.py`, `research/tests/swebench/test_assay_swebench.py` | 485 |
| 497 | retarget-grade-producer-and-harness-events-tests | retarget | `research/tests/swebench/test_grade_producer.py`, `research/tests/swebench/test_harness_events.py` | 485 |
| 498 | retarget-producer-failed-and-solve-and-grade-tests | retarget | `research/tests/swebench/test_log_projection_oracle_producer_failed.py`, `research/tests/swebench/test_solve_and_grade_topology.py` | 485 |

### Beyond the block: not written

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 499 | retarget-confirmatory-runner-and-script | retarget | `research/swebench/confirmatory.py` (line 15, parenthesized import), `research/scripts/assay_swebench_confirmatory.py` (line 22, `Verdict  # noqa: E402`) | 485 |
| 500 | retarget-run-suite-with-salvage-test | retarget | `research/tests/assay/test_run_suite_with_salvage.py` (line 16) | 485 |

Each needs a number outside 479–498 and a writer that reads its files in full. After 499 and 500, `git grep -n 'substrate.evaluation' -- research` prints nothing, and the only importers of the old path are substrate-ui's two files.

## Coverage

| Instance | Card |
| --- | --- |
| E1, D1 | 479 |
| D2, N1 | 480 |
| D3, D4 | 481 |
| D5, D6 | 482 |
| E2 | 483 |
| D7 | 484 |
| P1, D8 | 485 |
| E3, N2 | 486 |
| R1 | 487 |
| I1, I2 | 488 |
| I3, I4 | 489 |
| I5, I6 | 490 |
| I7, I8 | 491 |
| I9, I10 | 492 |
| I11, I12 | 493 |
| I13, I14 | 494 |
| I15, I16 | 495 |
| I17, I18 | 496 |
| I19, I20 | 497 |
| I21, I22 | 498 |
| I23, I24 | 499 (not written) |
| I25 | 500 (not written) |

Every instance has one card; none has two.

## Settled

Each on the three grounds of `../sdd-kit-3/AGENTS.md` "Resolve-and-record". `process/BLACKBOARD.md` was not written; these entries are the record. Settled 1–16 of `DECK-chunk-1.md` bind these cards; cited there by number.

- **C1. `conformance/` stays a package.** Decision: the folder keeps its six modules; its `__init__.py` states `run_conformance`, `CheckResult`, `ConformanceReport` and `Status` (479); each module gets one line naming its checks (480–482). Comment 15's question "is this the right place for these files?" is answered by the plan's row for `conformance/`, "Each file says in one line which check it is", which keeps the folder. Grounds: project — plan, "Packages: kept only where a folder holds several modules"; the plan's `conformance/` row; SDD — hard rule 6; practice — the httpx `__init__.py` pattern the plan names. Revisit never.
- **C2. `installation/` stays a package through pass 5.** Decision: its one module is not moved up a level in pass 1; its `__init__.py` states `substrate_home` (483). Grounds: project — substrate-ui imports `substrate.installation.home` in 19 files, and the plan keeps every path substrate-ui imports working until pass 5; a module `installation.py` cannot serve the submodule path (chunk 1, Settled 2); SDD — hard rule 6; practice — Python reference 5.2, a dotted submodule needs a package. In-repository importers keep `substrate.installation.home`, a path that stays. Revisit in pass 6, when the package becomes `installation.py`.
- **C3. `evaluation/assay_format.py` becomes `src/substrate/assay_format.py`.** **Wrong, overruled 2026-12-17.** This put modules named for kinds of code at the package root. The root holds the parts and nothing else (plan, pass 1); every piece lives in the part it serves.  Decision: the module moves to the package root under its own name (485); `evaluation/` keeps a re-export and an `__init__.py` that states it (486) until substrate-ui moves; every repository importer is retargeted (487–500). Not `research/`: substrate-ui imports the module from the installed `substrate` package, and `research/` is not in the wheel (`[tool.hatch.build.targets.wheel] packages = ["src/substrate"]`). Not a new folder: the plan, "A folder with nothing to state is not a package; its module moves up a level". The name: the module holds the on-disk format of an assay run (cells, meta, report and cases files, the `Verdict` and reason vocabulary), and `assay_format` already says so; "evaluation" is the name comment 17 rejects. Grounds: project — comment 17, the plan's `evaluation/` row ("Placed by the card writer on the kit's grounds"), the plan's substrate-ui rule; SDD — hard rule 7, one home per name; practice — Fowler, *Move Function* and *Collapse Hierarchy* applied to a folder, and parallel change for the old path. Revisit in pass 5, when substrate-ui imports `substrate.assay_format`.
- **C4. Comment 17 is carried out by 485 and 486; the NOTE goes with 486.** Decision: 486, the last card that answers it, removes the NOTE. Grounds: project — the plan's table puts comment 17 in pass 1, and "A NOTE comment is removed by the card that carries it out"; SDD — one concept per card; practice — n/a. Revisit never.
- **C5. `evaluation/__init__.py` states its submodule, not the 21 names.** Decision: `from . import assay_format` and `__all__ = ["assay_format"]`. The package's one public part is the old module path; re-exporting the 21 names a second time would state a surface nobody imports (`git grep 'from substrate.evaluation import'` prints nothing in either repository). Grounds: project — the plan's gate asks for "an `import` and an `__all__`"; SDD — the simplest change that meets the gate; practice — PEP 484 re-export rules, chunk 1 Settled 6. Revisit in pass 6, which removes the package.
- **C6. Descriptions of files with none.** Decision: `result.py`, `run_checks.py`, `record_checks.py`, `home.py` and `assay_format.py` each get one sentence, as chunk 1's gap-B cards did for tests. Grounds: chunk 1 Settled 5 and 9; plan gate "Every module docstring opens with one plain sentence"; PEP 257. Revisit never.

## Cross-package

Importers or shared files that lie with another second-half package or chunk:

- `src/substrate/cli/conformance.py:12` imports `substrate.conformance.report`. No card here moves that module; the CLI chunk needs no change. 479 makes `substrate.conformance` also offer `run_conformance`; the CLI may keep the submodule path.
- `pyproject.toml` lines 254 and 261 list `substrate.models`, `substrate.tools`, `substrate.topologies` and `substrate.cli` beside this chunk's modules. Card 487 replaces a substring only, so it holds whether it runs before or after another chunk's card that edits other entries of the same lines; its `git diff --numstat` assertion assumes no other uncommitted change to the file.
- `src/substrate/__init__.py:11` imports `.installation.home` (chunk 1's file, now built). It keeps working; no card here changes it.
- substrate-ui: `substrate_boundary.py:40` (`substrate.evaluation.assay_format`) and 19 files (`substrate.installation.home`) keep their paths until pass 5 (chunk 1 Settled 12). `tests/test_assay_report_route.py:4` names the old path in a docstring.

## Seen outside the chunk

Found while reading files that retarget cards change; not this chunk's files and not carded here: `research/assay/cells.py:3–10` (multi-paragraph docstring naming "the substrate-ui server"); `research/tests/assay/test_assay_coding.py:3` (docstring cites "Sprint (review cracks 1, 2, 6)"); no module docstring in `research/tests/assay/case_results.py`, `test_assay_report_arm_fields.py`, `test_assay_report_unpublishable.py`. These look missed by the gap-B list of `DECK-chunk-1.md`; the reviewer of that list decides.

## Checklist C on the 20 written cards

- C1, C3: each card names one change and one checkable property; at most two files.
- C2: every template section is filled; each signal contract reads "None — behavior-preserving".
- C4: every card quotes the exact old and new lines with line numbers read from the files at `fbddbee4`.
- C5: the one created path, `src/substrate/assay_format.py`, does not exist (`git ls-files src/substrate/assay_format.py src/substrate/assay_format` prints nothing).
- C6: every named test exists (checked with `ls`); 486–498 depend on 485.
- C7: every assertion is a `sed`, `grep`, `wc` or `python -c`.
- C8: each card runs the tests covering its files, `ruff check` and `ruff format --check` on them, `mypy` on changed `src/substrate` files only, `lint-imports` only on 487.
- C9: no record changes by design.
- C11: every check passes on exit 0; no count of findings stands in for a check.
- C12: no test is removed or skipped.
