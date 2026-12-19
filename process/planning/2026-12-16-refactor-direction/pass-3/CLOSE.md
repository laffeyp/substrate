# Pass 3: closed

*2026-12-19. Branch `pass3-run2` in substrate and in substrate-ui, cut from the end of pass 2. Nothing is pushed or merged to `main`.*

## Built

162 cards, one commit each: 150 in substrate, 12 in substrate-ui. Every file on the list in `CHUNKS.md` is carded and built, or its deck says why it needs no change.

One stop, at card 239: the dead-code check of substrate-ui refused it, because the script the card changes had been the only reader of `subscription` that the check could see. Card 250 was written for it and the build resumed (E5).

The pass was first closed on 2026-12-18 and reopened: the library appended about 12% fewer events a second than pass 2 left it, and `Subscription` and `ViewShape`, which the plan removes in this pass, still stood. Cards 301 to 310 and 331 to 347 mended both.

## The checks, run once on the finished tree (substrate `ab93d7ba`; substrate-ui `555a0030`)

| Check | Exit | Result |
| --- | --- | --- |
| `ruff check .` | 0 | all checks passed |
| `ruff format --check .` | 0 | 510 files |
| `mypy` | 0 | 188 source files |
| `lint-imports` | 0 | 9 contracts kept |
| `scripts/strip_comments.py --check` | 0 | |
| `pytest tests/test_structure.py` | 0 | 193 passed |
| `substrate conformance`, the speed check included | 0 | 16 passed, 1 deferred by the spec |
| `scripts/diff_regenerated_records.py` | 0 | 12 of 12 records match |
| `pytest tests research/tests` | 0 | 1,857 passed, 8 skipped (opt-in) |
| substrate-ui: `pytest tests` on this substrate | 0 | 2,344 passed, 11 skipped (opt-in) |

Tests collected in substrate: 1,685 before, 1,865 after. The new ones cover the new forms and the pieces of the run.

Speed, one probe on both libraries (pass 2's `conformance/performance.py`, less its import of `ViewShape`), eight rounds in turn: pass 2 gave 60,841 appends a second on average, pass 3 gave 62,823.

## The plan's gate

- The Bus and the run read the Topology's parts. `Registration` and its kin, `SubscriptionIndex`, `Subscription`, `ProducerShape`, `ViewShape` and `EmbeddedShape` are gone from the code of both repositories.
- `SLF001`, `FBT001` and `N818` are on for the library and find nothing. The contract that keeps input and output out of the declaring parts holds.
- Every new public form has tests and a conformance check. Every old form is marked deprecated.
- The committed run records did not change.

A Producer of a live run is cancelled by the TerminationPolicy, which answers an event another Producer emits. Card 308 tests it, and the plan's pass 5 moves substrate-ui's interrupts to it.

## Not run

The live command-line agent tests, the Docker tier, and the packaged app.

## Left for later passes

- Pass 5: a tool's progress still enters through `inject_event`; the session's Views are in the old form.
- Pass 6: the specs still name `Subscription`.
- Comment 14, in `producer/failure.py`, still stands. The plan gives it to pass 1.
- `DECK-record.md`, `DECK-parts.md` and `DECK-run.md` list breaks of the rules that no pass names, and one fault: `try_canonical` raises for a dict key that holds a lone surrogate.
