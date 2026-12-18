# REVIEW: pass 1, second half — findings and their corrections

*2026-12-17. Each finding below was confirmed by a reviewer with a command. Each correction was made by hand with the Edit or Write tool, after the card was read in full; no script, `sed` or redirect touched a card file. No source file was edited, no card was applied to any tree, nothing was committed, and `process/BLACKBOARD.md` was not written. Probes on scratch copies of source files (named in the cards that use them) checked line counts, `ruff format`, `ruff check` and `mypy --strict`.*

## Corrections to existing cards

| # | Card | Finding | Correction |
| --- | --- | --- | --- |
| 1 | 229 | The edit replaces line 78 with two lines, so the `if` is line 78, the `assert` line 79 and `assert template…` line 80; the card said 79, 80, 81. | Step 1's closing sentence and both `sed -n` assertions now name lines 78 and 79. |
| 2 | 278 | `__getattr__` used `importlib.import_module`, which `scripts/check_string_loads.sh` bans outside `src/substrate/cli/`; the pre-commit hook and CI run that script. | `__getattr__` now resolves each of the twelve names with its own `from . import <module>` branch, the form of `runtime/__init__.py`; `import importlib` is gone. The file is 119 lines, not 73 (scratch copy: `wc -l` 119, `ruff format --check` and `ruff check` exit 0). The import assertion checks `from typing import TYPE_CHECKING, Any`, twelve `        from . import ` lines and no `importlib`; a new assertion runs `scripts/check_string_loads.sh` on the staged file. |
| 3 | 388, 389 | The scope says each name in `__all__` is the object its module defines; the assertion checked identity for one or a few names. | Each assertion now maps every name in `__all__` to the module it is imported from and checks `getattr(package, name) is getattr(module, name)` for all of them (24 names in 388; 10 and 14 in 389), and that the map and `__all__` hold the same names. |
| 4 | 429, 430, 432, 433, 482 | Cards 347 (`cli/__init__.py`, `cli/inspect.py`), 348 (`cli/resume.py`, `cli/run.py`) and 349 (`conformance/record_checks.py`) change these files first; the cards said no earlier card did. | 429 and 430 name 347, 432 and 433 name 348, 482 names 349 as a prerequisite; each header names the one import line the earlier card changes and states that the quoted lines and line counts are unchanged by it. |
| 5 | 464, 465 | `git grep ToolCancelled -- '*.py'` in substrate-ui matches `harness/fixtures/code/tools.py:249` and `:270`, a fixture with its own class, so the assertion failed. | 464's assertion is now `sh -c "! git -C ../substrate-ui grep -nE 'from substrate[.a-z_]* import .*ToolCancelled|substrate[.]tools[.]tool[.]ToolCancelled'"`, run 2026-12-17 with exit 0. The notes of 464 and 465 now say the fixture names its own `ToolCancelled` and that no substrate-ui file imports it from substrate. |
| 6 | 487 | Card 361 deletes `pyproject.toml` line 216 first, so the lines 237, 254 and 261 the card cited are 236, 253 and 260 when it runs. | 487 cites lines 195, 236, 253 and 260 (each with its `fbddbee4` number beside it), names 361 as a prerequisite, and reads `pyproject.toml` at 290 lines. |
| 7 | 459, 460, 461, 462, 463, 465, 466, 467 | Assertions of the form "`wc -l < F` prints N" compare output, not an exit code. | Each is now `test "$(wc -l < F | tr -d ' ')" = N` returns 0. |
| 8 | 501 | The prerequisite note said 487 changes line 254, which 501 quotes; 487 changes lines 195, 236, 253 and 260 (after 361). | The note now says 487 changes those four lines, that of 501's lines it changes only 260, outside the substring step 2 replaces, and that it does not change line 254. |
| 9 | 528, 529 | The notes said `git grep -lE …` prints nothing; it prints the scripts themselves. | 528: it prints `research/scripts/assay_container_run.py` and `research/scripts/assay_host_run.py`. 529: it prints `research/scripts/assay_swebench_run.py` only (`git grep -lE 'assay_swebench_run|flask_solve' fbddbee4 -- '*.py'`). |
| 10 | 626, 629, 632, 648 | An expected line holding backticks sat inside a single-backtick span. | Each such expected line is now in a `text` fenced block under "prints this line:". The same defect in 430, 432, 433 and 651, found while reading those cards, is corrected the same way (double-backtick spans in 430–433, a fenced block in 651). |
| 11 | 648 | Replacing blank line 3 of `tests/kernel/test_error_hierarchy.py` leaves one blank line before a top-level `def`; `ruff format` requires two. | Step 1 now inserts the docstring after line 2 and keeps both blank lines; the file is 30 lines; the assertions check lines 4–5 blank and line 6 the `def`. Settled G5 of `DECK-chunk-2-remaining.md` now says replace-line-3 holds only when the next line is not a `def`, `class` or decorator, with the probe (`ruff format --check --stdin-filename x.py -`: one blank line before `def`, `class` or `@d` exits 1; two blank lines before `import` exits 1). Card 645, whose next line is an `import`, stays as written. |
| 12 | 630, 651 | Test counts in the observation contract were wrong. | 630: "six and six tests". 651: "one and nine tests". |

## New cards

| Card | What | Prerequisites |
| --- | --- | --- |
| 660 | `examples/adversarial_pair.py` and `examples/recursive_decomposition.py`: `_Body` removed, uses annotated `Body[Any, Any]` from `substrate.producer`, `Callable` dropped from the import (146 and 154 lines after). | 269, 566, 277, 571 |
| 661 | `examples/conversation/engine.py` and `examples/research_sweep.py`: `_Body` and `_Factory` removed; `_Factory`'s use becomes `Callable[[], Body[Any, Any]]`, the type of `Producer.state` (Settled G7); `research_sweep.py` imports `Body` from `substrate.producer` (204 and 226 lines after). | 239, 568, 572 |
| 662 | Docstrings: `tests/kernel/test_declaration_state_shared.py`, `tests/kernel/test_subscription_index.py`. | none |
| 663 | Docstrings: `tests/agents/models/test_metadata_probes.py`, `tests/agents/models/test_ollama_connection.py`. | 504, 503 |
| 664 | Docstrings: `tests/kernel/test_producer_timeout_error.py`, `tests/kernel/test_robustness_ingestion.py`. | none |
| 665 | Docstrings: `tests/agents/patterns/test_coding_gate_kills_its_group.py`, `tests/record/test_read_last_envelope.py`. | none |
| 666 | Docstrings: `research/assay/coding.py`, `research/assay/statistics.py`. | none |
| 667 | Docstrings: `research/assay/agency.py`, `research/tests/assay/test_agency.py`. | none |
| 668 | Docstrings: `research/scripts/agency_assay.py`, `research/scripts/assay_workspace_gate.py`. | 527 |
| 669 | Docstrings: `tests/examples/conversation/test_score_command.py`, `research/tests/assay/test_assay_stats.py`. | none |

For each file of 662–669, every card that lists it under "Files created" or "Files modified" was found by the S4 search of the deck; 080, 086, 088 and 100 are built at `fbddbee4`, and 503, 504 and 527 change only import lines, which the new cards do not quote. Each docstring block is followed by a blank line and an `import`, so replacing the block with one line keeps the form `ruff format` requires (scratch copies of all sixteen files: `ruff format --check` exit 0, line counts as each card states). The tests named in 660–669 passed on the tree at `fbddbee4` with cards 001–228 built (34 passed for 660–661; 178 passed for 662–669).

The deck `DECK-chunk-2-remaining.md` holds the new inventory rows (A-1 to A-4, B-1 to B-16), the card table rows 660–669, Settled G7 and G8, and checklist C for 660–669.
