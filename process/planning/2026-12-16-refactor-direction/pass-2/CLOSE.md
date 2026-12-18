# Pass 2: closed

*2026-12-18. Branch `pass2` in substrate and in substrate-ui, cut from the end of pass 1. Nothing is pushed or merged to `main`.*

## Built

76 cards, one commit each: 71 in substrate, 5 in substrate-ui. One stop: card 097's new line did not state its type, and `mypy` refused it; the card was corrected and the build resumed. No code was repaired by hand.

The review before the build found two faults that would have stopped it, both callers the first searches missed: two substrate-ui tests that gave `frame` a dict, and a test helper that replaces a method of the Runtime.

## The checks, run once on the finished tree (`65fd9f41`; substrate-ui `34f3a730`)

| Check | Exit | Result |
| --- | --- | --- |
| `ruff check .` | 0 | all checks passed, with `ANN401` on for the library |
| `ruff format --check .` | 0 | 480 files |
| `mypy` | 0 | 179 source files |
| `lint-imports` | 0 | 8 contracts kept |
| `scripts/strip_comments.py --check` | 0 | |
| `pytest tests/test_structure.py` | 0 | 184 passed |
| `substrate conformance --no-perf` | 0 | |
| `scripts/diff_regenerated_records.py` | 0 | 12 of 12 records match |
| `pytest tests research/tests` | 0 | 1,677 passed, 8 skipped (opt-in) |
| substrate-ui: `pytest tests` on this substrate | 0 | 2,344 passed, 11 skipped (opt-in) |

Tests collected: 1,673 before, 1,685 after. The new ones cover `Topology.describe`, `terminal_output`, and a pause recorded without a condition.

Speed, `substrate conformance` check 15, three runs each, alternating: pass 1 gave 58,918, 59,801 and 59,772 appends a second; pass 2 gave 60,890, 59,920 and 60,076. The floor is 40,000.

## The gate of the form

1. `src/substrate` holds none of `from_envelope`, `build_envelope`, `append_envelope`, `TriggerContext`, `run_manifest`, `class Lifecycle`, `group_in`, `ready_in`.
2. `"substrate."` is written in `event/kinds.py` only.
3. `bus/` and `runtime/` build no lifecycle payload as a dict. The value inside `ProducerFailed.budget_exceeded` stays a dict, as the form says.
4. `ANN401` finds nothing in the library.

## Not run

The live command-line agent tests, the Docker tier, and the packaged app.

## Left for later passes, in the plan

- Pass 3: the View as one object; `verify_line`, which lets a bare encoding error out for one kind of damaged line; `SLF001`, `FBT001` and `N818`.
- Pass 5: substrate-ui's import of `substrate.runtime.lifecycle_events`, which now only re-exports `event/lifecycle.py`; pass 6 removes the path.
- Pass 6: the specs and the vocabulary, which still name `ContextBody`, `TriggerContext` and the envelope.
