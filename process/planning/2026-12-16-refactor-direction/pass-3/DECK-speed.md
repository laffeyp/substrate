# Deck: speed, cards 301–308

The group is what the append path works out again for every event, and the test of the plan's line on interrupts: the seven files `CHUNKS.md` lists, and five more that the cards change. The cards are written against `0dca9921`. All twelve were read in full with the Read tool. Cards 309–330 are unused.

## Concerns

- Nothing may be slower than pass 2. `CHUNKS.md`, "speed", names five places where pass 3 does again for each event what pass 2 did once.
- Technical spec §6.5: the index is "Built once at registration freeze, immutable for the run", and a lookup is "two dict gets plus iteration over actual matches".
- The plan, pass 5, "Interrupts": an interrupt is an event from a Producer, and what it stops is the TerminationPolicy's to decide. "Nothing outside a run calls into it."

## Searches

Run from the root of the worktree at `0dca9921`. Pass 2 is `../../pass2/substrate` at `b0ba9bf9`, read only.

### S1. The rate

Pass 2's `conformance/performance.py`, copied to a folder outside both repositories with its relative imports made absolute, run on each library in turn, three times, the best of four runs of 20,000 events each time:

| Library | Events a second |
| --- | --- |
| pass 2 | 67,102; 66,556; 66,059 |
| pass 3 | 58,161; 57,973; 57,241 |

That is 15.1 µs an event against 17.3. The machine gives higher numbers than `CHUNKS.md` has; the gap is of the same size, 13%.

### S2. The pieces

Each piece was timed alone, with a record that writes nothing, in nanoseconds for one event of the probe:

| Piece | Pass 2 | Pass 3 |
| --- | --- | --- |
| the Views found and updated | 162 | 293 |
| the Routes looked for | 120 | 216 |
| the Triggers found and answered, five | 1,052 | 1,865 |
| the declared version | 126 | 259 |
| the whole resolution | 2,270 | 2,450 |
| the append | 222 | 226 |
| `consult` | 522 | 815 |
| the comparison with the awaited Producer | none | 102 |

### S3. Values a part works out each time it is read

`git grep -nP -A1 '@property' -- src/substrate/{producer,trigger,route,view}`, read for those the append path reads. Pass 2 held each of them in a `ProducerKindReg`, `TriggerReg` or `RouteReg`, filled once:

```
src/substrate/producer/producer.py:47    kind                 318 ns
src/substrate/trigger/trigger.py:84      event_types
src/substrate/trigger/trigger.py:92      firing_policy         24 ns
src/substrate/trigger/trigger.py:96      effective_cooldown
src/substrate/trigger/trigger.py:102     id                 2,194 ns
src/substrate/route/route.py:26          wire_name            308 ns
src/substrate/route/route.py:43          event_types
src/substrate/route/route.py:51          id                   744 ns
```

`kinds` of each part, and `View.producers`, are read only when the Bus is opened or the Topology described.

### Found by reading and measuring

- The names of S3 other than `event_types` are read when a Trigger fires or a Route stages, which the probe never does, so the rate does not show them. Cards 302, 303, 304.
- The five places of `CHUNKS.md` together save about 1.4 of the 1.7 µs that S2 and the flush add up to. The rest is in `consult`, which reads the Bus through properties. Card 306.
- Two frozen dataclasses are made for each event in `bus/resolution.py`, in pass 2 also. Card 302, which rewrites their module, makes them Structs.

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 301 | dispatch-reads-its-stored-positions | finish | `bus/dispatch.py` | 122 |
| 302 | an-emission-is-resolved-from-what-its-producer-knows | finish | `producer/producer.py`, `bus/resolution.py` | 061, 063, 069, 127 |
| 303 | a-trigger-answers-from-what-it-works-out-once | finish | `trigger/trigger.py`, `trigger/firing.py` | 073, 123, 125, 152 |
| 304 | a-route-works-out-its-names-once | finish | `route/route.py` | 066, 077 |
| 305 | the-bus-counts-the-producers-that-ended | finish | `bus/open_bus.py`, `tests/bus/test_open_bus.py` | 128 |
| 306 | the-policys-context-is-a-struct | finish | `termination/policy.py` | 130 |
| 307 | only-a-resumed-run-looks-for-its-producer | finish | `topology/runtime.py` | 134, 138, 147 |
| 308 | an-interrupt-is-an-event-the-policy-answers | add | `tests/topology/test_runtime.py` | 134, 148 |

**Build order: the order of the numbers.** No file is changed by two cards of this deck, no card needs another of it, and none is changed by cards 331–346 of `subscription`. No card changes a run record.

## Every instance and its card

| Instance | Card |
| --- | --- |
| `parts_reached_by`, the set and the sort | 301 |
| `_declared_version`, the dict | 302 |
| `answer`, the properties | 303 |
| `answer`, the two methods | 303 |
| `consult` with `ended`, the sum | 305 |
| `consult`, the rest of the difference | 306 |
| `_write_until_done`, the comparison | 307 |
| S3 `Producer.kind` | 302 |
| S3 the four of `Trigger` | 303 |
| S3 the three of `Route` and `Slot` | 304 |
| the interrupt | 308 |

## Every file of the group

| File | Cards |
| --- | --- |
| `bus/dispatch.py` | 301 |
| `bus/resolution.py` | 302 |
| `bus/open_bus.py` | 305 |
| `trigger/firing.py` | 303 |
| `termination/terminator.py` | needs none: it reads `ended`, which card 305 makes a number kept, and makes a `TermContext`, which card 306 makes a Struct |
| `topology/runtime.py` | 307 |
| `tests/topology/test_runtime.py` | 308 |

## What the cards should give

The pieces as the cards write them, timed alone in a small file typed for the purpose: about 2.0 µs less an event than today, against the 1.7 µs to win back. This is an estimate from pieces. No card was applied, so the rate itself has not been measured.

For the supervisor, at the close: run the probe of S1 on both libraries, alternating, with nothing else running. If pass 3 is still below pass 2, the pieces of S2 say where.

Two cases stay slower than pass 2 in one place:

- **A View that follows a Producer, with no View on the event's kind.** The search for Views takes 204 ns against 124. The searches for Routes and Triggers for the same event take 64 and 114 against 102 and 146, so the event costs 10 ns more, if it reaches a Trigger. When Views match by kind and by Producer at once, the search takes 234 ns against 262.
- **A `Predicate` in place of a bare function** costs one call more, 25 ns for each Trigger asked. It is what a rule object is (comment 10). The probe of S1 uses bare functions; this library's own probe uses Predicates, and so reads about 0.13 µs an event lower.

## Cross-package

Files outside the group that a card changes: `producer/producer.py` (302), `trigger/trigger.py` (303), `route/route.py` (304), `termination/policy.py` (306) and `tests/bus/test_open_bus.py` (305). None is on the list of `subscription`.

For `subscription`, in files on its list or changed by its cards, and not touched here:

- **`trigger/context.py:58–60`, `_held_name`**, builds the namespaced name at each read of a View or a Slot, also when there is no namespace. It takes 65 ns a read; pass 2 read the name directly. Returning `wire_name` first when `self._namespace is None` takes it away.
- **`view/standard.py:140–144`, `_count_instance`**, copies the whole count at each start and end of a Producer, where the old `StartedCompletedCounts` raised one number. It was not timed.

`process/WORKING_AGREEMENT.md` needs nothing: its rows on the parts, the Bus, `Dispatch` and `Firing` stay true.

## Settlements

- **What a frozen part works out is kept with `functools.cached_property`.** Grounds: rule 12, the standard library has it; rule 16, the value is still worked out from the fields and has one home; the plan, "The Bus and the run read only the parts", which rules out a second table of registered parts. The fields of a frozen part cannot change under it, and `dataclasses` leaves it out of `==`, `hash`, `repr` and `replace`.
- **`ended` is a number the Bus keeps.** It could be worked out from the counts, and card 128 did that on rule 16. Grounds: `CHUNKS.md`, "Nothing may be slower than pass 2", and the measurement. It is raised in one line and set in one.
- **`Dispatch` keeps positions, not parts.** Ground: rule 16; a table of parts beside the table of positions would hold the order twice. A table from position to part was timed too: 112 ns against 114 for five parts, and 265 against 234 when two tables match.
- **The values made for each event are Structs.** Ground: rule 16, "or the project's own equivalent such as a msgspec `Struct`"; the library already has `Event` and every lifecycle event in that form.
- **No test measures speed.** Ground: `tests/conformance/test_performance.py` says why throughput is not a unit test, and conformance check 15 is its place.
- **Tests.** Two are added, in cards 305 and 308. None is removed or changed.

## Checks made

- A script compared each old block with its file in memory: each occurs once, at the lines the card gives. It wrote nothing into the tree and no card.
- The final text of each of the eleven files was given, from memory, to `ruff format` and `ruff check` with the repository's settings. No finding is left.
- `mypy --strict` passes on a small file typed for the purpose, with the shapes of the cards: a frozen generic dataclass with cached properties and a subclass of it, a part read through a Protocol, and the Structs. Run, it shows that the cached values stay out of `==`, `hash`, `repr` and `replace`.
- The test of card 308 was run from a folder outside the repository against the library as it is, and passes.
- The tests the cards run pass today: `tests/` `bus`, `trigger`, `route`, `producer`, `termination`, `predicate`, `topology`, `runtime`, `topologies`, `record` and `conformance`, with `test_structure.py` and `test_public_api.py`, gave 836 passed and 1 skipped.

No card was applied to any tree. The new code has not been run inside the library, and `mypy` has not read it there.
