# Pass 3: not closed

*Reopened 2026-12-19. The library is slower than pass 2 left it, and `Subscription` and `ViewShape`, which the plan removes in this pass, still stand. Cards 301 on mend both. What follows is the state of 2026-12-18.*

*2026-12-18. Branch `pass3-run2` in substrate and in substrate-ui, cut from the end of pass 2. Nothing is pushed or merged to `main`.*

## Built

135 cards, one commit each: 126 in substrate, 9 in substrate-ui. Every file on the list in `CHUNKS.md` is carded and built, or its deck says why it needs no change.

One stop, at card 239: the dead-code check of substrate-ui refused it, because the script the card changes had been the only reader of `subscription` that the check could see. Card 250 was written for it and the build resumed (E5).

## The checks, run once on the finished tree (substrate `973babdd`; substrate-ui `20e445e1`)

| Check | Exit | Result |
| --- | --- | --- |
| `ruff check .` | 0 | all checks passed |
| `ruff format --check .` | 0 | 510 files |
| `mypy` | 0 | 188 source files |
| `lint-imports` | 0 | 9 contracts kept |
| `scripts/strip_comments.py --check` | 0 | |
| `pytest tests/test_structure.py` | 0 | 193 passed |
| `substrate conformance --no-perf` | 0 | 15 passed, 1 deferred by the spec, 1 skipped (speed) |
| `substrate conformance` | 0 | 16 passed, 1 deferred by the spec |
| `scripts/diff_regenerated_records.py` | 0 | 12 of 12 records match |
| `pytest tests research/tests` | 0 | 1,853 passed, 8 skipped (opt-in) |
| substrate-ui: `pytest tests` on this substrate | 0 | 2,344 passed, 11 skipped (opt-in) |

Tests collected in substrate: 1,685 before, 1,861 after. The new ones cover the new forms and the pieces of the run.

Speed, the probe of check 15, three runs each, alternating: pass 2 gave 63,996, 61,768 and 62,466 appends a second; pass 3 gave 55,480, 54,837 and 53,266, about 13% fewer. The floor is 40,000. Technical spec §18 allows a release to be at most 20% slower than the one before.

## The plan's gate

- The Bus and the run read the Topology's parts. `Registration` and its kin, `SubscriptionIndex`, `ProducerShape` and `EmbeddedShape` are gone.
- `SLF001`, `FBT001` and `N818` are on for the library and find nothing. The contract that keeps input and output out of the declaring parts holds.
- Every new public form has tests and a conformance check. Every old form is marked deprecated.
- The committed run records did not change.

`Subscription` and `ViewShape` are not removed, as the plan's table has it; they are marked deprecated. The old View form and substrate-ui use them until pass 5.

## Not run

The live command-line agent tests, the Docker tier, and the packaged app.

## Left for later passes

- Pass 5: substrate-ui cancels a Producer of a live run through `Runtime`. Pass 6 removes `Runtime.run` as a public entry, and the plan names no form that takes its place.
- Pass 5: a tool's progress still enters through `inject_event`.
- Pass 6: its list of removals does not name `Subscription`, `ViewShape`, the old `View(name, make, decode)` or the five projection classes.
- Comment 14, in `producer/failure.py`, still stands. The plan gives it to pass 1.
- Faults and breaks of the rules that no pass names are listed in `DECK-record.md`, `DECK-parts.md` and `DECK-run.md`. One is a fault: `try_canonical` raises for a dict key that holds a lone surrogate.
