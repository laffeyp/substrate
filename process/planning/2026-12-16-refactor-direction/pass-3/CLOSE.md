# Pass 3: closed

*2026-12-19. Branch `pass3-run2` in substrate and in substrate-ui, cut from the end of pass 2. Nothing is pushed or merged to `main`.*

## Built

162 cards, one commit each: 150 in substrate, 12 in substrate-ui. Every file on the list in `CHUNKS.md` is carded and built, or its deck says why it needs no change.

One stop, at card 239: the dead-code check of substrate-ui refused it, because the script the card changes had been the only reader of `subscription` that the check could see. Card 250 was written for it and the build resumed (E5).

The pass was reopened twice. On 2026-12-18 the library appended about 12% fewer events a second than pass 2 left it, and `Subscription` and `ViewShape`, which the plan removes in this pass, still stood; cards 301 to 310 and 331 to 347 mended both. On 2026-12-19 the app's own tests, which the first close had left out, found four faults. Each was mended by hand, with a test:

| Fault | Commit |
| --- | --- |
| Live sessions and build runs had lost the tools `add` and `mul` | substrate `b188af9a`, substrate-ui `45f56977` |
| The app did not start again straight after a crash: the new server gave up while the old one was stopping | substrate-ui `97142872` |
| Compaction left the tool list out of its count, scaled the whole history up, and dropped the first message | substrate-ui `120947ee` |
| The live tests of compaction hid the logins of Claude and Codex, and the commit test expected an old command | substrate-ui `120947ee` |

## The checks, run once on the finished code (substrate `b188af9a`; substrate-ui `120947ee`)

| Check | Exit | Result |
| --- | --- | --- |
| `ruff check .`, `ruff format --check .` | 0 | 511 files |
| `mypy` | 0 | 189 source files |
| `lint-imports` | 0 | 9 contracts kept |
| `scripts/strip_comments.py --check`, `tests/test_structure.py` | 0 | |
| `substrate conformance`, the speed check included | 0 | 16 passed, 1 deferred by the spec |
| `scripts/diff_regenerated_records.py` | 0 | 12 of 12 records match |
| substrate: `pytest tests research/tests` | 0 | 1,858 passed, 8 skipped (opt-in) |
| substrate-ui: `pytest tests` | 0 | 2,350 passed, 11 skipped (opt-in, run below) |
| substrate-ui: live tests with Claude, Codex, Kimi | 0 | 22 passed |
| substrate-ui: build, web unit tests, the harness's own tests | 0 | |
| the app's gates: every gate and check of the index, `file_service_parity` among them | 0 | 196 passed |
| on the visible desktop: `new_window`, `two_installs` | 0 | both passed; the installed app was untouched |
| the app, built and signed: a conversation, its windows, a restart after a crash | 0 | |
| the built app: 35 conversations and flows | 1 | 34 clean; `cli_discovery` fails because `cursor-agent` is not logged in on this machine |

Before the four mends, on substrate-ui `555a0030`, 21 scenes played on pass 2 and on pass 3 gave the same answers. After the checks one script changed, `scripts/release.sh`: its test step ran in an environment without the app's packages and stopped. The release script has not been run since.

Tests collected in substrate: 1,685 before, 1,866 after. The new ones cover the new forms and the pieces of the run.

Speed, one probe on both libraries (pass 2's `conformance/performance.py`, less its import of `ViewShape`), eight rounds in turn: pass 2 gave 60,841 appends a second on average, pass 3 gave 62,823.

## The plan's gate

- The Bus and the run read the Topology's parts. `Registration` and its kin, `SubscriptionIndex`, `Subscription`, `ProducerShape`, `ViewShape` and `EmbeddedShape` are gone from the code of both repositories.
- `SLF001`, `FBT001` and `N818` are on for the library and find nothing. The contract that keeps input and output out of the declaring parts holds.
- Every new public form has tests and a conformance check. Every old form is marked deprecated.
- The committed run records did not change.

A Producer of a live run is cancelled by the TerminationPolicy, which answers an event another Producer emits. Card 308 tests it, and the plan's pass 5 moves substrate-ui's interrupts to it.

## Not run

- Any test through `cursor-agent`, until it is logged in.
- The comparison of the app's screens with pass 2's, picture by picture.
- The SWE-bench tests in `research/`, which need Docker and do not test the app or the library.

## Left for later passes

- Every topology in the library and the session is still a function that returns a `Topology`; the examples become classes in pass 4, the rest in pass 5.
- `Topology.baseline` is not a part; it goes in passes 5 and 6.
- Pass 5: a tool's progress still enters through `inject_event`; the session's Views are in the old form.
- Pass 6: the specs still name `Subscription`.
- Comment 14, in `producer/failure.py`, still stands. Pass 1 left it; the plan now gives it to pass 4.
- `DECK-record.md`, `DECK-parts.md` and `DECK-run.md` list breaks of the rules that no pass names, and one fault: `try_canonical` raises for a dict key that holds a lone surrogate.
