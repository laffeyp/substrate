# Pass 1, run 2: closed

*2026-12-18. Branch `pass1-run2` in substrate and in substrate-ui. Nothing is pushed or merged to `main`.*

## Built

341 cards, one commit each: 337 in substrate (first commit 11:05, last 11:53), 4 in substrate-ui. One stop: card 027's structure check selected a file the card does not change (`view/__init__.py` is the end of `code_review/__init__.py`); the check was corrected and the build resumed. No code was repaired by hand.

## The gate, run once on the finished tree (`66ce9d5f`)

| Check | Exit | Result |
| --- | --- | --- |
| `ruff check .` | 0 | All checks passed, with the form's codes in `pyproject.toml` |
| `ruff format --check .` | 0 | 477 files |
| `mypy` | 0 | 179 source files, no issues |
| `lint-imports` | 0 | 8 contracts kept |
| `scripts/strip_comments.py --check` | 0 | |
| `pytest tests/test_structure.py` | 0 | 184 passed, none excused |
| `substrate conformance --no-perf` | 0 | the speed check is skipped by that flag |
| `scripts/diff_regenerated_records.py` | 0 | 12 of 12 records match |
| `pytest tests research/tests` | 0 | 1,665 passed, 8 skipped (opt-in: speed, live command-line agents, Docker) |
| substrate-ui: `pytest tests` on the new substrate | 0 | 2,344 passed, 11 skipped (opt-in) |

Tests collected: 1,657 before, 1,673 after. The 16 more are the structure test's cases for the new files; no test was removed.

## The plan's gate

- `src/substrate/` is the form's target tree, and `OPEN_REASON` is gone.
- No empty file but `py.typed`; every `__init__.py` states its names.
- Every module opens with one plain sentence.
- The tests, the conformance checks and the run records are unchanged.

## Not run

The speed check, the live command-line agent tests, the Docker tier, and the packaged app.

## Left for later passes, in the plan

The code inside the files (rules 11 to 21): `ANN401` in pass 2, `SLF001`, `FBT001` and `N818` in pass 3, the examples and command line in pass 4, the rest in pass 5.
