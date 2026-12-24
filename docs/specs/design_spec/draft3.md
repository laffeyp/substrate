# Substrate — Design Specification

**Status:** DRAFT 3 · **Owner:** the spec maintainer · **Companions:**
kernel specification (v15), product specification (DRAFT 9),
technical specification (DRAFT 7)

**Changes from DRAFT 2 (2026-12-24, after pass 6 of the refactor of
2026-12-16):** the code rewrite DRAFT 2 waited for has landed, so §3
and §4 show the `Topology` declaration and the parts' constructors in
place of the retired `b.…` builder calls; the package is `substrate`,
installed as `substrate-kernel`, and its command is `substrate` (§3,
§5–§7, §10); the CLI's commands and flags are those it has (§5), and
each terminal block is the output of a run of the §3.3 topology; §9
gives the reasons for the declaration that was chosen; §11 records the
questions the code has settled.

**Changes from DRAFT 1 (design-amendment pass, boundary refactor
sequence stage 2, 2026-11-24):** the count of pieces is **nine**, not
eight (§1, §2); a topology is a frozen, validated declaration built
from typed parts, so the builder methods are no longer "the contract"
or "the vocabulary" (§4.1) — the normative authoring form is the
`Topology` declaration in technical spec §16, and the `b.…` code in §3
and §4 shows the retired builder form kept for narrative continuity
until the stage-3-and-later code rewrite lands. No change to the CLI
UX, error UX, or future-UI sections. Grounds:
`process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md`.

This is the third of three artifacts. It covers the **felt experience**
of using the substrate: how the API reads, how the CLI behaves, what
users see when things fail, and what a UI could look like even though
v1.0 ships none. It does not cover runtime semantics (kernel v15),
product requirements (product spec), or implementation internals
(technical spec).

**Format.** Adapted from the Rust RFC template (Motivation, Guide-level
explanation, Reference-level explanation, Rationale and alternatives,
Prior art, Unresolved questions, Future possibilities), with explicit
UX sections (CLI, error visibility) and user journeys grounded in
concrete walkthroughs. The split between guide-level (§3 first-hour
experience, §7 journeys) and reference-level (§4 API, §5 CLI, §6
error UX) follows Rust RFC discipline: teach the design narratively
first, pin it precisely second.

**Normativity.** §4 and §5 bind the implementation. §3 and §7 are
narrative — they describe the experience the design must produce but
don't add new contracts. §8 (alternatives) and §9 (prior art) explain
the design rather than constrain it.

---

## Contents

1. What this is
2. Design principles
3. First-hour experience (guide-level)
4. API design (reference-level)
5. CLI UX (reference-level)
6. Error and observability UX
7. User journeys
8. Future UI sketches
9. Rationale and alternatives
10. Prior art
11. Unresolved questions
12. Document history

---

## 1. What this is

A design spec for the surface a user touches. v1.0's surfaces are a
Python library (the nine pieces + `Topology` + runtime + the typed
`Record` read surface + test helpers) and a CLI (`run`, `resume`,
`tail`, `narrate`, `inspect`, `replay`, `validate`, `stats`,
`conformance`). The future-UI section exists not to design
something that ships in v1.0 but to make F-API-6 ("any UI buildable
on public surfaces alone") concrete — if sketching a UI reveals a
missing public hook, that's a v1.0 design bug found cheaply.

The product spec is what the substrate IS and what it does. The
technical spec is what bytes go on disk and what the writer cycle
looks like. The design spec is what code a user writes and what they
see when they run it.

---

## 2. Design principles

These are cross-cutting commitments that the API, CLI, and future UI
all share. They're upstream of every specific design choice in §4
and §5.

**Vocabulary consistency with the kernel.** Producer, Event, Bus,
View, Predicate, Trigger, Route, TerminationPolicy, and the run record
— the nine pieces; Topology names the arrangement made from them. The
library uses these words. The CLI uses these words. Error messages use
these words. No anthropomorphic synonyms (no "agent", "actor",
"speaker"), no marketing reframes (no "workflow", "step", "task"). The
substrate has nine pieces; the design spec keeps them nine.

**Structured output everywhere.** The runtime never returns natural
language. `explain_producer` returns a typed `Explanation` record, not
a string. The CLI's `inspect --why` prints structured fields, not
prose. Error messages have typed fields (`error_kind`, `at_path`,
`sequence`) that downstream tools can parse. A user who wants prose
asks an LLM-reader Producer to generate it; the substrate doesn't.

**Errors are events when possible, typed exceptions when they can't
be.** A failed Producer emission becomes
`substrate.ProducerEmittedInvalidEvent` on the log. A failed
Trigger `input` becomes `substrate.InputBuildFailed` on the log. A
Predicate exceeding budget becomes `substrate.PredicateQuarantined`
on the log. Things that happen before a run starts (registration
errors, file-not-found, lock contention) are typed Python
exceptions — but they carry the same fields the log events would.

**Sequence numbers everywhere identification happens.** Anything the
user looks at — error messages, inspect output, replay output,
divergence reports — cites sequence numbers. "At seq 1247" is the
universal precise referent. Never "around the third trigger" or "in
that section."

**One way to do common things, escape hatches for uncommon things.**
Halt-with-resume is one recipe, `pause_await_input`. Retry with the
failure's context is one Route and one Trigger (§4.5). Custom
behavior is possible — Views, Predicates, Triggers, Routes and
TerminationPolicies take functions — but the common case is short.

**The CLI is implementable on public APIs alone.** F-API-6 in the
product spec is normative: the CLI uses no private hooks. This is a
design constraint on the public API surface — if the CLI needs
something, it must be exposed publicly. The CLI is the standing
existence proof.

**Names are nouns; methods are verbs that match.** `Topology.run()`,
`Topology.resume()`, `Record.open()`, `RunResult.record_root`,
`Runtime.start_producer()`. No `do_run` or `process_event_loop` or
`execute_topology_pipeline`.

**Type ergonomics matter.** The public API is fully typed (`py.typed`,
F-API-1). Generics are used where they buy something — `View[T]`
parameterizes on payload — and avoided where they don't. A user
writing a topology should see clean type-checker output, not
`Generic[A, B, Generic[C, D]]` casserole.

**Failure paths are as designed as success paths.** What the user sees
when their topology fails to register, when their Predicate gets
quarantined, when their run pauses for input, when their record gets
corrupted — all are specified here, not left to the implementation.

---

## 3. First-hour experience (guide-level)

The canonical "from zero to a working topology in under an hour"
walkthrough. This section is narrative. Every code block runs against
the code as it stands, and every terminal block is the output of the
§3.3 topology, run as `run-002`; instance ids and hashes differ from
run to run.

### 3.1 Install

```
$ pip install substrate-kernel
```

The distribution `substrate-kernel` installs the import package
`substrate` and the command `substrate`. No model SDK, no broker, no
daemon.

### 3.2 The smallest topology

A topology with one Producer and one TerminationPolicy. Counts to
three and finalises.

```python
# count_to_three.py
import asyncio
from msgspec import Struct
from substrate import Initial, Producer, Topology, threshold_count


class CountReached(Struct, frozen=True):
    n: int


async def counter(_: None, /):
    for n in range(1, 4):
        yield CountReached(n=n)


count = Producer(counter, (CountReached,))
topology = Topology(
    producers=(count,),
    initial=(Initial(count, None),),
    termination=threshold_count("substrate.ProducerCompleted", 1),
)


async def main():
    result = await topology.run("./run-001")
    print(result.status, result.record_root)


asyncio.run(main())
```

Run it:

```
$ python count_to_three.py
finalised run-001
```

Look at the record:

```
$ ls run-001/
events-000001.open.jsonl  manifest.json
```

Each line of the events file is one frame: `crc`, `kind`, `payload`,
`producer`, `schema`, `seq` and `t`, in canonical JSON. Lifecycle
events use the reserved `substrate.` prefix; application events
(`CountReached`) don't. Every event has a sequence number, and the
Producer is identified consistently.

### 3.3 Two Producers with a Trigger

A counter Producer emits three numbers. A Trigger on each
`CountReached` event starts a doubler Producer, which doubles the
number.

```python
from substrate import Initial, Producer, Topology, Trigger, quiescence


class Double(Struct, frozen=True):
    n: int


class Doubled(Struct, frozen=True):
    original: int
    doubled: int


async def doubler(given: Double, /):
    yield Doubled(original=given.n, doubled=given.n * 2)


count = Producer(counter, (CountReached,))
double = Producer(doubler, (Doubled,))
topology = Topology(
    producers=(count, double),
    triggers=(Trigger(on=CountReached, start=double, input=lambda c: Double(n=c.event.n)),),
    initial=(Initial(count, None),),
    termination=quiescence(),
)
```

A Trigger has `on` (the event types it watches), `start` (the
declared Producer it starts), `input` (how to build that Producer's
input from the context), and optionally `when` (a Predicate; by
default always true) and a firing policy. `PerEvent`, the default,
fires once per matching event; `Once` fires only the first time;
`PerKey(fn)` fires once per distinct extracted key; `WhileTrue` fires
while `when` holds, throttled by its cooldown. Its id on the record
derives as `<what-it-starts>-on-<event>`: `doubler-on-count-reached`.

```
$ substrate tail run-002
seq=0     substrate.RunStarted               config={'admission': 1024, 'budget_us': 100, 'fsync': 'Interval', ...}  run_id=01MAN6HZ69WB3VBQNMW5QJ6Z4P
seq=1     substrate.TriggerFired             factory=counter  firing_key=__initial__  input_sha256=sha256:7423...
seq=2     substrate.ProducerStarted          producer={'instance': '01MAN6HZ6AGWB78PZVN13QG6QE', 'kind': 'counter', 'parent': None}
seq=3     CountReached                       producer=counter[01MAN6HZ6AGWB78PZVN13QG6QE]  n=1
seq=4     substrate.TriggerFired             factory=doubler  firing_key=None  input_sha256=sha256:2bfd...
...
seq=19    substrate.TerminationMatched       decision=finalise-run  policy=quiescence
seq=20    substrate.RunFinalised
```

### 3.4 Inspecting why a Producer started

```
$ substrate inspect run-002 --producer "doubler[01MAN6HZ6DHHV6VQPZN29ZDKFS]" --why
producer=doubler[01MAN6HZ6DHHV6VQPZN29ZDKFS]
parent=01MAN6HZ6AGWB78PZVN13QG6QE
caused_by:
  seq=4  TriggerFired
    trigger=doubler-on-count-reached
    firing_key=None
    input_sha256=sha256:2bfd14f43d17fc7cea24e0917a8879b4b2f880b8baeec1b9d90fbaad655e71bd
```

The cause is one Trigger firing. `inspect --seq 4` shows that firing
whole, with `resolved_input={'n': 1}`, the literal input the doubler
was given. The hash makes it citeable across runs.

### 3.5 Replay

```
$ substrate replay run-002 --level 2
[OK] Level 2 replay successful.
Frames replayed: 21
Decisions verified: 4 (all inputs verified by hash)
```

Level 2 reconstructs every Trigger firing and every termination
decision from the recorded events, and checks the hash of every
resolved input, without re-running any Producer. The decisions are on
the log; replay reads them.

`--level 3a` also checks that the run could be done again: every
Producer kind declared `deterministic=True`, and the replay ceiling
`3a`. Level 3(b), byte-identical re-execution, is deferred by product
amendment A1.1; `--level 3b` reports the deferral.

---

## 4. API design (reference-level)

The public surface, with the design decisions behind each piece.
`docs/api.md` lists every name of `substrate.__all__`.

### 4.1 `Topology`

A topology is one frozen declaration built from typed parts:

```python
topology = Topology(
    producers=(writer, checker),
    views=(writer_text,),
    triggers=(Trigger(on=CodeChunk, when=Predicate(ends_a_declaration), start=checker,
                      input=checker_input),),
    routes=(Route(on=CheckResult, into=last_check, transform=lambda e: LastCheck(e.ok)),),
    initial=(Initial(writer, WriterInput(task="...")),),
    termination=quiescence(),
)
```

The constructor validates it before any run: it refuses two Producers
that derive one kind, two Triggers or Routes that derive one id, a
Trigger that starts an undeclared Producer, and a Trigger or Route on
an event no Producer emits. A topology of one's own is a class that
extends `Topology` and gives its parts to `super().__init__`.

**Why a declaration, not decorators.** Decorators put registration at
module-import time, which makes registration order depend on import
order. A declaration is a value: it mutates nothing, is validated in
its constructor, and runs as many times as it is asked to.

**Why typed parts.** The piece names are the substrate's vocabulary,
and the typed constructors — `Producer`, `View`, `Trigger`, `Route` —
*are* the vocabulary: an author writes `Trigger(on=Candidate,
start=adjudicator, …)` and the type checker and the editor navigate
every reference by object. The IDE's autocomplete is the discovery
surface.

**Names derive from the parts.** A Producer's kind derives from its
body's function name, a Trigger's id from what it starts and what it
is on, a View's name from its type. `name=` pins one where two would
otherwise derive the same. The names are identifiers in the record
(`trigger_id`, `route_id`) and kebab-case there.

**`Initial(producer, input)`** starts a Producer at run open, attributed
to `RunStarted`. Several initial Producers all start at run open.

### 4.2 Producers

A Producer is declared from its typed body: an async generator
function that takes the input and yields payload Structs.

```python
def writer_body(model_endpoint: str):
    async def writer(given: WriterInput, /):
        async with httpx.AsyncClient() as client:
            async with client.stream("POST", model_endpoint, json=...) as response:
                async for chunk in response.aiter_text():
                    yield CodeChunk(text=chunk)
    return writer


writer = Producer(writer_body(ENDPOINT), (CodeChunk,))
```

Configuration (`model_endpoint`) is closed over by the function that
makes the body — it is topology configuration, not Producer input
(F-PROD-3). The input is what the run records.

**`emits` is a tuple of msgspec Struct classes.** All the application
event kinds the Producer may yield. Anything else is recorded as
`substrate.ProducerEmittedInvalidEvent`.

**Event schemas are frozen Structs.** `msgspec.Struct` subclasses with
`frozen=True`. Producer inputs are isolated by the runtime: each
Producer receives its own copy of its recorded input, decoded from the
record's bytes (F-PROD-3, amended 2026-10-09).

The rest of the declaration is optional: `deterministic=True` (the
same input yields the same output, which replay level 3a requires),
`budget=Budget(...)` (its caps), `schema_version`, `key` and `name`.

### 4.3 Predicates

A Predicate is a rule over a context that answers yes or no:

```python
def ends_a_declaration(c) -> bool:
    return c[writer_text].rstrip().endswith(("\n}", "\n;"))


Trigger(on=CodeChunk, when=Predicate(ends_a_declaration), start=checker, input=checker_input)
```

The Trigger's `on` pre-filters: the rule is asked only when a
`CodeChunk` lands. For a Trigger's `when` the context is a `Ctx`: the
event as `c.event`, its `seq` and `producer`, View values as
`c[view]` and Slot values as `c[slot]`. A Predicate takes its name
from its rule, and the name goes into the id of the Trigger that uses
it.

**Predicates are budget-enforced** (D-9, 100µs default,
`budget_us`). The runtime measures wall-time per call, counts
consecutive violations, and quarantines after k=3 (`hysteresis_k`).
A quarantined predicate yields `substrate.PredicateQuarantined` on the
log; subsequent matching events skip it. A topology should not call
the network from a predicate. A rule over a shipped View, such as
`kind_count`, stays within the budget.

**Predicate composition.** `p & q`, `p | q`, `~p`. These
short-circuit, so `cheap & expensive` skips `expensive` when `cheap`
is false.

### 4.4 Triggers

`Trigger(on, start, input, when=always, policy=None, cooldown=None,
name=None)`.

**`start`** is the declared Producer to start, by object. The
`Topology` constructor refuses a Trigger whose Producer it does not
hold.

**`input(c) -> input`** builds the Producer's input from the `Ctx`:
the event that fired, Views and staged Slots. The input is recorded in
`TriggerFired` as `resolved_input`, with its hash.

**Firing policies**, from `substrate`:

```python
from substrate import Once, PerEvent, PerKey, WhileTrue

Trigger(..., policy=Once())
Trigger(..., policy=PerEvent())
Trigger(..., policy=PerKey(lambda event: event.payload["row_id"]))
Trigger(..., policy=WhileTrue())
```

`PerKey` takes a key-extraction callable over the `Event`. The extracted key is
canonically encoded (D-7) before deduplication. The key value is
recorded as `firing_key` in `TriggerFired`.

**Cooldowns**, from `substrate.trigger`:

```python
from substrate.trigger import Logical, WallClock

Trigger(..., cooldown=Logical(appends=100))   # at most once per 100 appends
Trigger(..., cooldown=WallClock(seconds=1))   # at most once a second; demotes replay
```

A `WallClock` cooldown is recorded in `RunStarted`, and the record's
`replay_ceiling` drops to `3b`. `substrate validate` reports it.

### 4.5 Routes

```python
last_failure = Slot(FailureContext)
Route(on=ProducerFailed, into=last_failure, transform=lambda e: FailureContext(e.error))
```

A Route stages `transform(payload)` into a typed `Slot` when an event
of its kind lands. A later Trigger's `input` reads it as `c[slot]`,
which is `None` until the Route has staged a value. The staging lands
as `substrate.InjectionApplied` on the record. The retry pattern is a
Route that stages the failure and a Trigger on `ProducerFailed` that
starts the Producer again with `c[last_failure]` in its input.

### 4.6 Views

```python
from substrate import kind_buffer, kind_count, kind_latest, producer_buffer

writer_text = producer_buffer(writer)
chunk_count = kind_count(CodeChunk)
last_check = kind_latest(CheckResult)
```

The shipped Views are made by these functions and by
`started_completed_counts`. A View of one's own is
`View(name, make, decode, on=..., fold=...)`: `make()` gives the empty
state, `fold(state, event)` the next state, `decode(state)` the typed
value.

```python
retry_counts = View(
    ViewName("retry-counts"),
    make=dict,
    decode=MappingProxyType,
    on=ProducerFailed,
    fold=lambda counts, event: {**counts, event.payload["producer"]["kind"]:
                                counts.get(event.payload["producer"]["kind"], 0) + 1},
)
```

`deterministic` (default `True`) declares whether the View's state is
canonically encodable (D-7) and takes part in N-DET-1. A View holding
non-canonical types sets `deterministic=False`; the runtime accepts it
but excludes it from determinism guarantees.

### 4.7 TerminationPolicy

```python
from substrate import (
    all_completed, all_of, any_of, cancel_all_others, finalise_on,
    pause_await_input, quiescence, threshold_count,
)

Topology(..., termination=all_completed())
Topology(..., termination=quiescence())
Topology(..., termination=pause_await_input(
    when=lambda context: context.counts("HumanReviewRequested") == 1,
    resume_condition="the architect provides a DecisionMade event",
))
```

Policies compose:

```python
Topology(..., termination=any_of(cancel_all_others(adjudicated), all_completed()))
```

`any_of` acts on the first composed policy that decides something
other than `CONTINUE`; `all_of` finalises only when every composed
policy agrees. A time limit on one Producer is
`Budget(wall_seconds=Cap(...))` on that Producer.

### 4.8 Running

```python
result = await topology.run(
    Path("./run-001"),
    persistent=False,                # default per-run
    fsync=Interval(100),             # default, from substrate.record.record_writer
    admission=1024,                  # default
    budget_us=100,                   # default
    hysteresis_k=3,                  # default
    writer_stats=False,              # opt-in
)
print(result.status)                 # RunStatus.FINALISED | PAUSED | FAILED
print(result.record_root)            # Path("./run-001")
print(result.final_event)            # the final Event
print(result.elapsed_seconds)
```

`topology.run(record_root, ...)` runs the declaration into a fresh
record and returns `RunResult`. A Topology runs as many times as it
is asked. `Runtime(record_root, ...)` is the machinery under it, and
code makes one itself only to reach a run while it goes on:
`start_producer`, `cancel_producer`, `live_instances`. A Runtime is
single-use; a second `run` raises `RuntimeError`.

### 4.9 Loading and inspecting records

```python
from substrate import Record, attach, replay
from substrate import explain_producer, trace_ancestry, view_at
from substrate import decisions_between, first_divergence

rec = Record.open(Path("./run-001"))                  # closed record
live = attach(Path("./run-001"))                      # live record (follower)

explanation = explain_producer(rec, "doubler[01JF...]")
ancestors = trace_ancestry(rec, "doubler[01JF...]")
state_at = view_at(rec, seq=42, view=writer_text)
decisions = decisions_between(rec, a=10, b=50)
diff = first_divergence(rec_a, rec_b)

result = replay(rec, level="2")
```

Each function returns a typed structure. `Explanation`, `Divergence`
and `ReplayResult` are accessed by field, not by string keys. Errors
are typed exceptions: `ProducerNotFoundError`,
`SequenceOutOfRangeError`, `RecordIncompleteError`.

### 4.10 Test helpers

```python
from substrate_testing.assertions import assert_event, assert_no_event, assert_sequence

def test_count_to_three():
    rec = Path("./fixtures/count_to_three")
    e = assert_event(rec, "CountReached", n=3)
    assert e["seq"] > 0
    assert_no_event(rec, "substrate.ProducerFailed")
    assert_sequence(rec, [
        "substrate.RunStarted",
        "substrate.TriggerFired",
        "substrate.ProducerStarted",
        "CountReached",
        "CountReached",
        "CountReached",
        "substrate.ProducerCompleted",
        "substrate.TerminationMatched",
        "substrate.RunFinalised",
    ])
```

The assertions live in `substrate_testing`, the testing package beside
the library. They return the matched event (or raise `AssertionError`
citing sequence numbers).

---

## 5. CLI UX (reference-level)

Every subcommand, its surface, and its output shape. `substrate
<command> --help` gives each one's options.

### 5.1 `substrate run`

```
$ substrate run --topology-module ./first.py:topology --root run-002
run-002
[finalised] run-002
```

`--topology-module path:attribute` loads a Python module from a path
and runs the `Topology` it names. **Security note (technical spec
§17):** the path is executed with the user's privileges. No sandbox.
`--root` is the record root (default `./runs/<run-id>`).

**Output format.** The record root goes to stdout on every exit,
success or failure, so shell scripts can use it; the status goes to
stderr. Add `--tail` to stream the application's events to stderr
while the run progresses; `--verbose` adds the `substrate.*` lifecycle
events. `--strict` exits nonzero when any Producer, input or predicate
failed, though the run finalised. `--persistent`, `--writer-stats` and
`--diagnostics` set the Runtime's options of the same names.

**Exit codes:**

| Code | Meaning |
|---|---|
| 0 | Run finalised normally (`substrate.RunFinalised`) |
| 1 | Run failed (e.g., View update raised, writer crashed) |
| 2 | Run paused awaiting input (`pause_await_input` policy) |
| 64 | Configuration error (CLI args, topology import failed, registration error) |
| 65 | Persistent-bus lock contention |
| 130 | SIGINT (user pressed Ctrl-C; runtime shuts down cleanly, record is complete to last fsync) |

### 5.2 `substrate tail`

```
$ substrate tail run-002
```

Prints the events of a live or closed record to stdout, one event per
line, columns aligned, payload fields after the kind (§3.3).

**Filters (required for usability at bus volumes):**

```
$ substrate tail run-002 --kind CountReached
$ substrate tail run-002 --producer counter
$ substrate tail run-002 --since 100
$ substrate tail run-002 --kind CountReached --producer counter --since 100
```

Filters compose with AND. `--kind` accepts comma-separated names.
`--producer` accepts a kind prefix (matches all instances) or a full
producer ref. `--since` takes a sequence number.

**Output format flags:**

| Flag | Effect |
|---|---|
| (default) `--format aligned` | Aligned human-readable; payload fields shown after the kind column |
| `--format jsonl` | Raw JSONL (the on-disk bytes; pipeable into jq) |
| `--follow` / `--no-follow` | Stay attached past the current end, or not |
| `--until-finalised` | With `--follow`, stop after the next `RunFinalised` |

`substrate narrate` tells the same record in prose, one line for each
application event and decision; `--summary` answers whether it worked.

### 5.3 `substrate inspect`

```
$ substrate inspect run-002 --producer "doubler[01MAN6HZ6DHHV6VQPZN29ZDKFS]" --why
```

prints the proximate cause (§3.4): one Trigger firing, or
`RunStarted` for initial Producers, or a resume event for resumed
Producers. For the full causal chain to `RunStarted`:

```
$ substrate inspect run-002 --producer "doubler[01MAN6HZ6DHHV6VQPZN29ZDKFS]" --ancestry
doubler[01MAN6HZ6DHHV6VQPZN29ZDKFS]  caused_by TriggerFired at seq=4 (trigger=doubler-on-count-reached)
counter[01MAN6HZ6AGWB78PZVN13QG6QE]  caused_by RunStarted at seq=1 (trigger=__initial__)
```

The other modes:

| Command | Output |
|---|---|
| `inspect <rec> --producer X --why` | proximate cause |
| `inspect <rec> --producer X --ancestry` | full causal chain |
| `inspect <rec> --seq N` | the event at sequence N, full payload |
| `inspect <rec> --between A B` | substrate.* decisions in [A, B] |
| `inspect <rec> --diff <other-rec>` | the first event where another record differs |

Every output cites sequence numbers. A View's value at a sequence is
`view_at` in the library (§4.9).

### 5.4 `substrate replay`

```
$ substrate replay run-002 --level 2
[OK] Level 2 replay successful.
Frames replayed: 21
Decisions verified: 4 (all inputs verified by hash)
```

Replay produces an exit code: 0 when the level holds, 1 when it fails,
is refused or is deferred. A Level 3(a) replay of a record whose
Producers did not declare themselves deterministic is refused:

```
$ substrate replay run-002 --level 3a
[FAIL] Level 3(a) refused: non-deterministic Producer kinds present: ['counter', 'doubler']
```

A wall-clock cooldown refuses it too, because it drops the record's
replay ceiling to `3b`. `--diff <other-rec>` prints the first event
where another record differs, under D-8 equivalence.

### 5.5 `substrate validate`

```
$ substrate validate --topology-module ./first.py:topology
2 Producer kinds, 1 Triggers, 0 Routes, 0 Views, 1 TerminationPolicy.
[OK] Topology validates.
```

Static topology lint. Runs nothing; it builds the declaration and
reports a part that listens to an event nothing emits or that no run
can drive, a missing TerminationPolicy, a wall-clock cooldown, and the
count of each part. Exit 0 when the topology can run, 64 when it is
refused. The `Topology` constructor refuses the same faults with a
typed error naming the part:

```
ValueError: trigger doubler-on-count-reached: starts undeclared producer doubler
```

### 5.6 `substrate conformance`

```
$ substrate conformance
Running 17 conformance checks (product §7)...
  [01/17] Retry enrichment                 ... PASS
  [02/17] Single legal cascade             ... PASS
  ...
  [06/17] Replay round-trip                ... DEFERRED (spec-amended A1.1)
  ...
  [17/17] InputBuildFailed visibility      ... PASS

16 passed, 0 failed, 1 deferred, 0 skipped. No check FAILED.
```

A deferred or skipped check is not a pass. A failing check prints its
measurement, as check 15 does with the appends a second it measured
against its floor. Exit code 0 if none failed, 1 if one did. Used in
CI as the release gate; `--no-perf` skips check 15.

### 5.7 `substrate resume` and `substrate stats`

`substrate resume ROOT --topology-module … --input path:function` goes
on with a paused run (§6.5). `substrate stats ROOT --sidecar
writer_stats` prints the last ten entries of a sidecar (§6.4).

---

## 6. Error and observability UX

How errors surface; how operators see what's happening; what users see
when things go wrong.

### 6.1 Registration errors

Caught synchronously when the `Topology` is constructed: before any
run starts, before any file is written. The error names the part and
what is wrong with it:

```
ValueError: trigger doubler-on-count-reached: starts undeclared producer doubler
```

A Topology with no initial Producer is a part for another to include;
`validate()`, which every run calls, refuses to run it with a
`RegistrationError`. Errors prevent the topology from running.

### 6.2 Runtime errors that become bus events

Per the load-bearing commitment ("nothing consequential is silent"),
runtime errors during a run land on the log:

| Situation | Event |
|---|---|
| Producer emits undeclared kind | `substrate.ProducerEmittedInvalidEvent` |
| Producer emits malformed payload (schema fails) | `substrate.ProducerEmittedInvalidEvent` |
| A Producer's body raises | `substrate.ProducerFailed` |
| Producer cancelled by policy | `substrate.ProducerCancelled` |
| Predicate exceeds budget k times | `substrate.PredicateQuarantined` |
| A Trigger's `input` raises | `substrate.InputBuildFailed` |
| Route `transform` raises | `substrate.InputBuildFailed` (scoped to route_id) |
| Termination policy fires | `substrate.TerminationMatched` |

Each carries typed fields including reason, sequence number, and
relevant identifiers. Users discover problems by querying the record:

```
$ substrate tail ./run-001/ --kind substrate.ProducerEmittedInvalidEvent
seq=42  substrate.ProducerEmittedInvalidEvent  producer=worker-3[01JF...]  reason="schema_violation"  detail="row at $.row.price: expected float, got str"
```

### 6.3 Runtime errors that don't become bus events

A small set, because the bus itself is the failure surface:

| Situation | Surface |
|---|---|
| View raises in `update()` | run terminates; `substrate.RunFinalised {reason: "view_failure"}` |
| Writer crashes | run terminates; the writer can't record its own death (technical spec §5.2 — do not write `RunFinalised` on a failed medium). Recovery on next start reports the truncated tail |
| Reentrant append from inside cycle | `ReentrantAppendError` raised; programming bug |
| Persistent-bus lock contention | `BusLockedError` raised when the run opens a locked record |
| Fsync failure | process crashes; technical spec §5.2 |

Operators get the truth from the record (for graceful failures) or
from the OS exit code and recovery output (for ungraceful ones). No
ghost "I think this happened" messages.

### 6.4 Writer-stats sidecar

When a run is started with `writer_stats=True` (`substrate run
--writer-stats`), the writer writes operational metrics to
`sidecar/writer_stats.jsonl` beside the record. The CLI prints the
last ten entries:

```
$ substrate stats run-002 --sidecar writer_stats
writer_stats: 2 record(s)
  admission_depth=0  at_seq=9  control_queue_depth=0  ended_total=1  quarantined_count=0  started_total=1
  admission_depth=0  at_seq=18  control_queue_depth=0  ended_total=4  quarantined_count=0  started_total=4
```

`substrate stats` reads the sidecar; the writer is not consulted.
Operators monitoring a live run pipe the file to their dashboard.

### 6.5 Halt-with-resume UX

A run that pauses on `pause-await-input`:

```
$ substrate run --topology-module ./review.py:with_human_review --persistent
```

The run prints its record root to stdout and exits with 2; the
`substrate.TerminationMatched` that ends the record names the
`resume_condition`.

The exit code 2 indicates pause (not failure). To continue:

- **Live writer.** `Topology.resume` — `await topology.resume(record_root, Initial(input_producer(...), input))`
  on the same topology the paused run used, with the first run started
  `persistent=True`.
- **Record at rest.** `append_input(record_root, Initial(input_producer(...), input))`
  when no `Runtime` holds the record — the same frames a live run
  writes: `TriggerFired`, `ProducerStarted`, the application event,
  `ProducerCompleted`, then pause restated or the next run's
  `RunStarted` per `docs/api.md`.

The CLI is `substrate resume <root> --topology-module … --input path:function`,
where `function()` returns the `Initial`; that is not a raw JSON line on
the lifecycle path.

The outside event is declared through `input_producer` and validated
like any Producer emission (payload Struct types in `emits`);
reserved `substrate.*` kinds are refused. It is not a special
"external injection" with only canonical whitelist and no
`producer_kind`.

**Resumable-terminal constraint.** A pausable topology MUST finalise on a
**process-local** condition — quiescence (`quiescence`) or a
count threshold (`threshold_count`) — and MUST NOT use `all_completed`.
`all_completed` compares started-vs-ended counts, but a pause trips while
the emitting Producer is still inflight, so its `ProducerStarted` has no
durable end across the pause: on resume the restored `started > ended` and
`completed >= started` can never be met, and the run would never finalise.
The runtime guards this — a resumed run that goes fully quiescent while its
policy still returns CONTINUE is recorded as a `RunFinalised` with reason
`"stuck_quiescent"` and FAILS loudly rather than hanging — but the correct
fix is to choose a process-local terminal. (The reference R-2 pipeline does
this and documents why.)

---

## 7. User journeys

Five canonical paths the design must make smooth. Each exercises a
specific slice of the surface.

### 7.1 First topology

**Goal:** from `pip install` to a working two-Producer pipeline, in
under an hour.

**Path:**

1. Install. `pip install substrate-kernel` works on Linux and macOS; a persistent record needs a POSIX lock.
2. Tutorial. `N-DOC-1` shipped: "First topology" walks through
   declaring two Struct schemas, writing two Producers, registering
   one Trigger, running, looking at the record.
3. Smell test. The user can read their own log file by eye and
   understand what happened.
4. Modify. The user adds a third Producer; nothing breaks.

**Critical UX touchpoints:** the registration error when a Trigger
starts a Producer the topology does not hold, the tail output the
first time they see it, the inspect output when they ask "why did this
Producer start."

### 7.2 Debugging a failed run

**Goal:** my run halted, I need to find out why and what to do.

**Path:**

1. The run exits non-zero.
2. User runs `substrate tail <record> --kind substrate.ProducerEmittedInvalidEvent`
   or similar to find the first failure.
3. User runs `substrate inspect <record> --seq <failed_seq> --why` to
   see the cause.
4. User runs `substrate inspect <record> --producer <involved> --ancestry`
   to trace upstream.
5. User identifies the bug (in their topology, in a Producer, in
   their data).
6. User runs again, possibly under `substrate run --tail` to watch
   live.

**Critical UX touchpoints:** the failure must be findable without
grepping through unstructured output. `--kind` filter is mandatory.
`--why` returns a typed cause, not a vague summary. Sequence numbers
make every reference unambiguous.

### 7.3 Replaying to understand a decision

**Goal:** something interesting happened in a past run; I want to
understand why a specific Trigger fired with the specific input it
got.

**Path:**

1. User runs `substrate tail <record> --kind substrate.TriggerFired` to
   find the firing of interest.
2. User runs `substrate inspect <record> --seq <firing_seq>` to see the
   full payload (including resolved input).
3. User calls `view_at(record, seq=<firing_seq>, view=<relevant_view>)`
   to see the state the Trigger's `input` saw.
4. If the user wants to test "what if the input had been different,"
   they fork and replay with alternates — currently extra work, see
   §8 alternatives.

**Critical UX touchpoints:** resolved inputs visible in `TriggerFired`
events; View state reconstructable at any sequence.

### 7.4 Composing for sharing

**Goal:** I built a useful topology; I want to publish it for others
to use as a Producer in their topology.

**Path:**

1. User names the events that cross from it, each an `Export`:
   ```python
   class MyAnswer(Struct, frozen=True):
       text: str
       confidence: float

   answer_exports = (Export(FinalAnswer, MyAnswer, lambda e: MyAnswer(e.text, e.confidence)),)
   ```
2. User publishes as a Python package (or shares the module).
3. Consumer declares a Producer that runs it:
   ```python
   from my_topology import AnswerTopology, answer_exports
   answer = topology_producer(
       AnswerTopology(), answer_exports, record_root=lambda given: given.inner_root
   )
   ```
4. Consumer's outer bus sees only `MyAnswer` events; the inner record
   is complete at its own root.

**Critical UX touchpoints:** the exports are one tuple. The consumer
wires the result like any other Producer. The inner record is
inspectable independently for debugging.

### 7.5 Diagnosing slowness

**Goal:** my topology is running, but it feels slow. Where's the time
going?

**Path:**

1. User adds `writer_stats=True` to the runtime config, reruns.
2. User pipes `sidecar/writer_stats.jsonl` to their dashboard, or
   runs `substrate stats` for a quick snapshot.
3. User identifies the bottleneck:
   - High admission depth → a Producer is emitting too fast for the
     writer. Look at which kind dominates.
   - High control queue depth → cascading Triggers are firing.
   - High fsync latency → durability policy too aggressive for the
     disk.
   - Quarantined predicates → user has a slow predicate. Look at the
     sidecar diagnostic records for which one.
4. User tunes: change fsync policy, add `--diagnostics` to find the
   slow predicate, increase admission bound.

**Critical UX touchpoints:** writer-stats sidecar is the only path to
substrate-level performance visibility. Without it, users can't
distinguish "my Producer is slow" from "the substrate is slow."

---

## 8. Future UI sketches

v1.0 ships no UI. This section sketches what a UI could look like,
to make F-API-6 (UI buildability on public APIs alone) concrete. If
sketching reveals a missing public surface, the API has a bug.

### 8.1 Trace UI

A timeline view of a run. X-axis is sequence number (not wall-clock —
sequence is the substrate's identity). Y-axis lists Producers, with
the runtime control plane as a special row at top. Each event is a
mark on the row of its Producer at its sequence.

```
                ↓ seq=0                                 seq=N ↓

  __runtime__   ▌RS  ▌TF  ▌PS  ▌PS  ▌PS                ▌TM ▌RF
  counter[01]              ━━━━━━●●●○
  doubler[02]                          ━━●○
  doubler[03]                              ━●○
  doubler[04]                                  ━●○
```

- ▌ = control-plane event
- ━ = Producer alive
- ● = ProducerEvent (application emission)
- ○ = ProducerCompleted
- Click on any mark → call `explain_producer` / `inspect`, show the
  payload in a side panel.
- Hover → tooltip with seq number and kind.

**Built on:** `attach(record)`, `decisions_between`, `explain_producer`,
the lifecycle vocabulary. All public.

### 8.2 Topology visualizer

A graph of the topology, generated from `RunStarted` (which carries
the full topology manifest). Nodes are Producer kinds; edges are
Triggers (with predicate identifiers) and Routes (with slot names).

```
   ┌─────────┐  task_assigned   ┌─────────┐  CodeChunk   ┌──────────┐
   │ planner ├──────[T1]───────▶│ writer  ├────[T2]─────▶│ checker  │
   └─────────┘                   └─────────┘             └──────────┘
                                      ▲                       │
                                      │      failure_context  │
                                      └─────────[R1]──────────┘
```

Clicking a Producer kind shows: schema descriptors, fingerprint,
all event kinds it can emit. Clicking a Trigger shows: predicate
identifier, firing policy, input slots. Clicking a Route shows:
source predicate, target slot.

**Built on:** the `RunStarted` payload structure. All public.

### 8.3 Diff viewer

Two records side by side, aligned on `first_divergence`. Up to the
divergence, the records are identical (the UI just shows them in
sync). At divergence, the two diverge visually — different colors,
side-by-side panels.

```
        Run A                            Run B
seq=0   substrate.RunStarted             substrate.RunStarted              [identical]
seq=1   substrate.TriggerFired           substrate.TriggerFired             [identical]
...
seq=7   ⚠ substrate.ProducerEmittedInvalidEvent  ⚠ RowTranslated row=3      ← FIRST DIVERGENCE
              reason=schema_violation              n=6
              detail="missing field price"
seq=8   substrate.TriggerFired (retry)   ─                                   ← A only
seq=9   ─                                substrate.TriggerFired (next)       ← B only
```

**Built on:** `first_divergence`, `Record.open`, `decisions_between`.
All public.

### 8.4 Operator dashboard

A live view of a running substrate. Reads the writer-stats sidecar
and the live record:

```
┌─ Run 01JFAB... (live, 14:32:01) ────────────────────────────────────┐
│                                                                      │
│  Cycles/sec    █████████ 8,421                                       │
│  Admission     ▌▌▌▌▌▌      6 / 1024 (latency ok)                    │
│  Control queue ▌            1                                        │
│  Fsync p99     ▌▌▌         120µs                                     │
│  Quarantined   ─           0                                         │
│                                                                      │
│  Recent events (last 5):                                             │
│  seq=14782  RowTranslated  row=4521  worker-2                        │
│  seq=14783  RowTranslated  row=4522  worker-1                        │
│  ...                                                                 │
└──────────────────────────────────────────────────────────────────────┘
```

**Built on:** sidecar/writer_stats.jsonl + `attach()` for the recent
events. All public.

### 8.5 What's missing

Each sketch lists what public surface it uses. Across all four, every
needed function or file is public. **No missing surfaces in v1.0** —
F-API-6 is achievable with the current design. If a sketch had
needed e.g. "writer subscribes to a debug channel," that would be a
v1.0 API bug. None of these do.

---

## 9. Rationale and alternatives

Why this design, what was considered, why not.

### 9.1 Declaration vs decorators

**Chosen:** a frozen `Topology` declaration of typed parts.

**Considered:** decorator-based registration (`@producer_kind("writer")`),
and builder methods (`b.producer_kind(...)`), the form of DRAFT 1.

**Rejected because:** decorators bind registration to module import,
making registration order depend on import order. A builder is a
third, mutable statement of the declaration. A frozen declaration
makes the parts explicit and code-reviewable, validates them in one
constructor, and runs as many times as it is asked.

### 9.2 One declaration vs incremental config

**Chosen:** one declaration that holds everything the run needs.

**Considered:** Runtime methods like `runtime.add_producer(...)` that
incrementally configure.

**Rejected because:** the kernel's `RunStarted` event captures the
full topology manifest at run start. Incremental configuration during
a run breaks that contract. The declaration matches the kernel
semantics.

### 9.3 Click vs Typer vs argparse

**Chosen:** `click` for argument parsing, `rich` for terminal
output.

**Considered:** `typer` (modern, decorator-based), stdlib `argparse`.

**Rejected stdlib argparse because** the CLI deserves a real CLI
library. Click is the mature, widely used Python CLI library;
substrate is a normal Python project and uses it like every other
normal Python project does.

**F-API-6 doesn't restrict library choice.** F-API-6 says: a UI built
on the substrate must be buildable against public substrate APIs
alone, with no private hooks. Click and Rich are external libraries,
not substrate-private hooks. The CLI using Click doesn't prevent
anyone from building a UI on the substrate's public API; the CLI is
still the existence proof that the public API is sufficient.

**Typer rejected** for the same reason most projects choose Click
over Typer: marginally more conventional, longer-supported, no
preference for either at the level that matters here.

### 9.4 Color in tail output

**Chosen:** muted colors that recede the control plane and surface
the data plane.

**Considered:** rainbow-by-Producer (every Producer instance gets a
distinct color).

**Rejected because:** with many short-lived Producer instances (the
common case in fan-out topologies), color exhaustion makes colors
meaningless. Color-by-kind would also work but conflicts with the
"runtime recedes" principle. The current choice supports the most
common reading pattern: scan for application events, drill into
specific Producers by id when needed.

### 9.5 Trigger targets: a Producer by object vs a kind string

**Chosen:** `start=producer`, the declared Producer itself.

**Considered:** `b.trigger("id", "kind_to_start", ...)`, a kind
string, positional.

**Rejected because:** a string can name a kind that does not exist,
and only a run finds out. An object reference is checked by the type
checker and refused by the `Topology` constructor when the topology
does not hold it.

### 9.6 Producer from a typed body vs a Producer class

**Chosen:** a Producer declared from its body, an async generator
function.

**Considered:** a Producer class with a `start` method.

**Rejected because:** the function form is simpler and asyncio-native.
Producer state, if any, lives in closures over the function that makes
the body. A class adds ceremony without enabling new patterns; the
substrate's load-bearing commitment ("all state lives on the log")
discourages Producer-internal state anyway.

### 9.7 Replay output format

**Chosen:** structured success/failure with sequence-cited divergence
locations.

**Considered:** silent on success, verbose only on failure.

**Rejected because:** users running `replay --level 3b` in CI need to
see what was replayed (frame count, Trigger count, hash verification
result). Silent success makes "did it actually do the check?"
ambiguous.

---

## 10. Prior art

Existing tools influenced — positively or negatively — the design
choices.

**LangGraph.** The closest existing thing in shape. Sequential
node-at-a-time execution; mutable shared state; statically declared
graph. Substrate deliberately rejects all three: concurrent
execution, append-only event log, dynamic Triggers. LangGraph's
Python API style (typed state objects, named nodes) is reasonable; we
take less from its decorator-based registration (see §9.1).

**Temporal SDK (Python).** Strong on persistence and replay. Workflow
decorators encapsulate long-running state. Substrate's run record is
similar in spirit (an event-sourced log that replays) but Temporal's
execution is sequential and broker-based. The SDK's `@workflow`
decorator pattern was considered (§9.1) and rejected for the
import-order reason.

**Pytest.** Heavily influenced the test-helpers design (F-API-4). The
`assert_event(rec, kind, **partial)` shape is pytest-fixture-style.
Pytest's "fixture is just a function" pattern is what Substrate
extends to Producers and Predicates — no class hierarchy.

**Click / Rich.** The standard Python CLI stack. Click handles
argument parsing, command groups, help text generation, exit codes.
Rich handles formatted terminal output (colors, tables, panels) with
proper TTY detection so output degrades cleanly when piped to a
file or grep. Substrate's CLI uses both like any other Python
project does (§9.3).

**OpenAPI.** Considered for documenting the API. Rejected because
OpenAPI is HTTP-shaped and Substrate is a library, not a service.
The `py.typed` marker plus generated docstring reference (mkdocstrings,
per technical spec §22.5) is the right shape.

**Datadog / Honeycomb dashboards.** Influenced the writer-stats
sidecar design. We do not ship a dashboard; we ship the underlying
JSONL stream and a quick `substrate stats` command, and document the
fields so anyone can build a dashboard.

**The Unix philosophy.** `tail`, `grep`, `diff`, `find`. The CLI's
single-purpose subcommands and pipeable output (JSONL, `--no-color`,
exit codes) follow this tradition. `substrate tail --format jsonl | jq` works.

**The Bezos 6-pager / narrative-prose-over-bullets discipline.**
Influenced this document's structure: prose paragraphs over dense
bulleted reference, with concrete code blocks and terminal outputs
that show rather than tell.

---

## 11. Unresolved questions

Resolve during 0.x against real topology authoring.

**Q-1.** Should `Initial(producer, input)` accept a function for the
input, as a Trigger's `input` is? Today the input is constructed when
the topology is declared, not at run start.

**Q-2.** Should there be a named way to declare common patterns, such
as a retry? Or do users write helpers as ordinary Python functions
that return parts?

**Q-3.** What does `inspect` default to — short form (one-line per
field) or long form (full payload)? Short is greppable; long is
readable. Today it is short.

**Q-4.** Settled by the code: `substrate tail` has `--follow` and
`--no-follow`, and `--until-finalised` stops after the next
`RunFinalised`.

**Q-5.** Color by kind (every kind gets a stable color) vs muted
recede. Real users will tell us; both are implementable.

**Q-6.** Should a Trigger's `on` accept a pattern of kinds for
hierarchical kind namespaces? Today it takes event types; a topology
with many related kinds will hit the friction.

**Q-7.** Settled by the code: `substrate resume` is a subcommand of
its own.

**Q-8.** Whether `substrate tail` should have a long format that
pretty-prints JSON payloads. Yes is more useful; no avoids the
dependency.

**Q-9.** Should there be a `substrate new-topology` scaffolder that
generates a starter file? Convenient for first-hour UX; ceremony for
no-one-else.

**Q-10.** Settled by the code: `record_root`.

---

## 12. Document history

- **DRAFT 1** — first synthesis. Format adapted from Rust RFC
  (Motivation/Guide-level/Reference-level/Alternatives/Prior art/
  Unresolved/Future possibilities) with explicit UX/journey sections
  (§3 first-hour, §5 CLI UX, §6 error UX, §7 user journeys, §8 future
  UI sketches). Builds on kernel v15, product DRAFT 7, technical
  DRAFT 5. Establishes the felt-experience contract: API ergonomics
  with concrete code examples; CLI UX with concrete terminal output;
  error visibility per principle 2 ("all state lives on the log");
  future UI sketches that prove F-API-6 buildability. Ten unresolved
  questions filed for 0.x.
- **DRAFT 2** — design-amendment pass for the boundary refactor
  (sequence stage 2, 2026-11-24). The count of pieces is nine, not
  eight (§1, §2). A topology is a frozen, validated declaration built
  from typed parts, so the builder methods are no longer "the
  contract" or "the vocabulary" (§4.1); the typed constructors are the
  vocabulary, and the normative authoring form is the `Topology`
  declaration in technical spec §16. The `b.…` code in §3 and §4 is
  kept as the retired builder form for narrative continuity until the
  stage-3-and-later code rewrite. Companion to product DRAFT 8 and
  technical DRAFT 6; vocabulary v0.5. Grounds:
  `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md`.
- **DRAFT 3** — 2026-12-24, after pass 6 of the refactor of
  2026-12-16. The code rewrite DRAFT 2 waited for has landed: §3 and
  §4 show the `Topology` declaration and the parts' constructors in
  place of the `b.…` builder calls. The package is `substrate`,
  installed as `substrate-kernel`, and the command `substrate`. §5
  gives the commands and flags the CLI has, with the output of a run
  of the §3.3 topology. §9 gives the reasons for the declaration.
  Q-4, Q-7 and Q-10 are settled by the code. Companion to product
  DRAFT 9 and technical DRAFT 7.

---

*The notes DRAFT 1 left for the next product and technical specs stand
in DRAFT 2.*

Sources for format research (see chat transcript):

Sources:
- [The Rust RFC Book — RFC 2333 Prior Art](https://rust-lang.github.io/rfcs/2333-prior-art.html)
- [Rust RFC template (0000-template.md)](https://github.com/rust-lang/rfcs/blob/master/0000-template.md)
- [arc42 template overview](https://arc42.org/overview)
- [arc42-template GitHub](https://github.com/arc42/arc42-template)
- [API Ergonomics — tychoish](https://tychoish.com/post/api-ergonomics/)
- [Stripe documentation teardown — Mintlify](https://www.mintlify.com/blog/stripe-docs)
- [How to Write API Documentation — AltexSoft](https://www.altexsoft.com/blog/api-documentation/)
