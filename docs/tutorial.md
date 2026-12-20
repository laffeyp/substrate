# First topology: zero to a working two-Producer run

A counter Producer emits three numbers. A Trigger fires a doubler Producer for each. That is the whole tutorial. New to the parts? [The README](../README.md#all-the-parts) names them.

Everything uses `substrate` only. Shape from design-spec §3.

## 0. Install

```
pip3 install --upgrade substrate-kernel
python3 -m substrate install
```

From a source checkout instead, in the `substrate/` directory: `uv venv --python 3.12`, then
`uv pip install -e ".[dev]"`, and prefix each command below with `uv run`.

Save each snippet below to `first.py` and run `python3 first.py`.

## 1. A single Producer

A Producer is an async generator. It takes typed input and yields typed Events — msgspec `Struct`s. A topology is a frozen `Topology` value built from typed pieces. The smallest one is a single Producer:

```python
import asyncio
from msgspec import Struct
from substrate import Initial, Producer, Topology, threshold_count


class CountReached(Struct, frozen=True):
    n: int


async def counter(_: None, /):
    for n in range(1, 4):
        yield CountReached(n=n)


count = Producer(counter, (CountReached,))           # the Producer, from its body and event types
topology = Topology(
    producers=(count,),
    initial=(Initial(count, None),),                 # start one counter at run open
    termination=threshold_count("substrate.ProducerCompleted", 1),  # end after it completes
)


async def main():
    result = await topology.run("./runs/first")
    print(result.status, result.record_root)


asyncio.run(main())
```

It prints `finalised runs/first`. That directory is a **run record** — the log on disk.

What you declared:

- `Producer(body, emits)` declares a Producer. `emits` is the tuple of Struct classes the body may yield. The kind on the record derives from the body's function name: `counter`. `schema_version` (default 1), `deterministic`, and `budget` are optional fields.
- `Topology(producers=..., views=..., triggers=..., routes=..., initial=..., termination=...)` is a frozen dataclass. Its constructor refuses a malformed topology before any run: two Producers deriving one kind, a Trigger starting a Producer not in `producers`, a Trigger or Route on a kind that neither a Producer nor the run itself emits. One without `initial` is a part for another topology to include, and cannot be run.
- Every event schema is `frozen=True`. Producer inputs are isolated differently: each Producer receives its own copy of its recorded input, decoded from the record's bytes (F-PROD-3, amended 2026-10-09).
- `Initial(producer, input)` starts one Producer at run open.
- `topology.run(record_root)` runs it into a fresh record. The declaration holds no run state, so one value runs many times.
- A `TerminationPolicy` decides when the run ends. `threshold_count(kind, n)` finalises after `n` events of `kind`; here, after the counter's one `substrate.ProducerCompleted`.

## 2. Add a Trigger and a second Producer

A Trigger creates new Producers when a Predicate over the bus holds. Fire a `doubler` on each `CountReached`:

```python
from substrate import quiescence
from substrate import Trigger


class Doubled(Struct, frozen=True):
    original: int
    doubled: int


class Double(Struct, frozen=True):
    n: int


async def doubler(inp: Double, /):
    yield Doubled(original=inp.n, doubled=inp.n * 2)


dbl = Producer(doubler, (Doubled,))
topology = Topology(
    producers=(count, dbl),
    triggers=(
        Trigger(
            on=CountReached,                      # the event kind it watches
            start=dbl,                            # the Producer it creates
            input=lambda c: Double(n=c.event.n),  # the typed input; c.event is a CountReached
        ),                                        # policy defaults to PerEvent: once per matching event
    ),
    initial=(Initial(count, None),),
    termination=quiescence(),                     # end when work settles
)
```

A Trigger takes `on` (the event Struct class, or a tuple of them), `start` (the declared Producer to create), `input` (builds the new Producer's input from the context), and optionally `when` (a `Predicate`, a cheap yes-or-no rule over the context, default always true), `policy` (`PerEvent` by default, or `Once`, `PerKey`, `WhileTrue`) and `cooldown`. The Trigger's id on the record derives as `<what-it-starts>-on-<event>`: `doubler-on-count-reached`. This run emits three `CountReached`, three `Doubled`, goes quiescent, and finalises.

`when` and `input` take one argument, a `Ctx` called `c` by convention:

- `c.event` — the matching event's payload, decoded to the Trigger's `on` type.
- `c[view]` — a declared View's typed value. See §2.5.
- `c[slot]` — a declared Route slot's staged value, or `None` if empty. See §2.6.
- `c.seq` and `c.producer` — the matching event's sequence number and emitting Producer.

> **`finalised` is not "it worked."** A run finalises whenever it reaches a terminal, even if a Producer raised, an `input_builder` raised, or a predicate quarantined. Failures are on the record as `substrate.ProducerFailed`, `InputBuildFailed`, or `PredicateQuarantined`, and the CLI prints `WARNING: N ProducerFailed` on `run`. `result.status` is still `finalised`. Inspect the record, or assert with `assert_event` / `assert_no_event`. `substrate run --strict` turns any such failure into a nonzero exit.

## 2.5 Gate on accumulated state (Views + Predicates)

A `when` that is always true fires on every event. Views gate on accumulated state — "fire once three are in":

```python
from substrate import Once, Predicate
from substrate import kind_buffer

seen = kind_buffer(CountReached)             # a View over every CountReached, decoded to a tuple


def three_in(c) -> bool:
    return len(c[seen]) >= 3                 # gate on the View


topology = Topology(
    producers=(count, dbl),
    views=(seen,),
    triggers=(
        Trigger(
            on=CountReached,
            when=Predicate(three_in),
            start=dbl,
            input=lambda c: Double(n=len(c[seen])),
            policy=Once(),                   # fire once, not on every CountReached after the third
        ),
    ),
    initial=(Initial(count, None),),
    termination=quiescence(),
)
```

A View is a deterministic incremental projection over the bus, declared in `views=` and read as `c[view]`. `kind_buffer(Struct)` is the shipped constructor; its name derives from the type (`kind-buffer-count-reached`). A `Predicate` takes its name from its rule, and the name qualifies the Trigger's id (`doubler-three-in-on-count-reached`), which tells two Triggers on one event and Producer apart; a lambda adds no qualifier. Predicates combine with `&`, `|` and `~`. A View read through `c[...]` but missing from `views=` raises `KeyError`; from `input` that records `substrate.InputBuildFailed` and the `WARNING` above surfaces.

## 2.6 Carry context forward (Route + `staged`)

A Route stages data from an event into a typed `Slot`. A later Trigger's `input` reads it as `c[slot]`, which is `None` until the Route has staged a value. That is how context flows into a Producer's next instantiation. A Route's `transform` takes the typed event payload directly, since it runs per event before any Trigger:

```python
from substrate import Route, Slot


class LastDoubled(Struct, frozen=True):
    value: int


last = Slot(LastDoubled)                     # the slot's name derives from its type: last-doubled
carry = Route(on=Doubled, into=last, transform=lambda e: LastDoubled(e.doubled))
# Topology(..., routes=(carry,)); a later Trigger's input reads it:  c[last]
```

The staging lands as `substrate.InjectionApplied` on the record. Context that reached a Producer is on the log. `example_topologies/pair_coding/topology.py` is the worked example: a navigator's suggestion is Routed into the driver's next chunk. From a checkout, `python -m example_topologies.pair_coding` runs it.

## 3. Read the record

The record is the product. Read it with the CLI or the API.

```
$ substrate tail ./runs/first
seq=0   substrate.RunStarted        (topology=..., baseline=...)
seq=1   substrate.TriggerFired      trigger=__initial__  factory=counter
seq=2   substrate.ProducerStarted   producer=counter[01J...]
seq=3   CountReached                producer=counter[01J...]  n=1
...
seq=N   substrate.RunFinalised
```

`tail` accepts `--kind CountReached`, `--producer counter`, `--since 100`. Filters compose with AND. `--format jsonl` prints the raw on-disk bytes; pipe into `jq`.

`tail` is every frame. `narrate` is the plot:

```
$ substrate narrate ./runs/first
seq     0  Run started (run_id=01J...).
seq     1  Initial trigger starts counter.
seq     3  counter -> CountReached (n=1)
seq     4  Trigger doubler-on-count-reached fired -> starts doubler.
seq    14  doubler -> Doubled (original=2, doubled=4)
seq    20  Run finalised.
```

Application events show as work; substrate lifecycle events (`ProducerStarted`, `ProducerCompleted`) hide by default. `--lifecycle` restores them. `--summary` answers *did it work?*:

```
$ substrate narrate ./runs/first --summary
Run finalised: 21 events.
  producers: 4 started, 4 completed, 0 cancelled, 0 failed
  work: CountReached=3, Doubled=3
```

Every authoring failure surfaces. A run that finalises with failures gets a `Run finalised WITH 2 FAILURES: ...` header on line one. Broken runs look broken.

Ask *why* a Producer existed:

```
$ substrate inspect ./runs/first --producer "doubler[01J...]" --why
producer=doubler[01J...]
parent=01J...
caused_by:
  seq=4  TriggerFired
    trigger=doubler-on-count-reached
    firing_key=None
```

From code:

```python
from substrate import read_record, explain_producer, narrate, view_at, kind_count

events = list(read_record("./runs/first"))                 # every envelope, in seq order
story = list(narrate("./runs/first"))                      # NarrationLine(seq, kind, text) per beat
exp = explain_producer("./runs/first", "doubler[01J...]")  # typed cause, cites the firing seq
count_at = view_at("./runs/first", 5, kind_count(CountReached))  # a View's value as of seq 5
```

## 4. Replay and diff

```
$ substrate replay ./runs/first --level 2
[OK] Level 2 replay successful.
Frames replayed: 21
Decisions verified: 4 (all inputs verified by hash)
```

Levels 1, 2, and 3(a) ship in v1.0, along with **D-8 log-equivalence** for diffing two records (`substrate inspect <a> --diff <b>`, or `first_divergence(a, b)`). D-8 compares runs modulo supplementary metadata: wall-clock `t`, run ids, per-run instance ids. **Level 3(b)** — byte-identical re-execution — is post-1.0 (see the README and product amendment A1.1). `--level 3b` reports the deferral rather than faking it.

## Next

- The pieces in depth: `docs/specs/kernel_spec/v15.md`.
- Packaging a topology as a reusable factory, running it from the CLI, dual-mode, and adding it to the examples: `docs/adding-a-topology.md`.
- Twenty example topologies that run from the command line: `example_topologies/README.md`.
- The three reference topologies (an ensemble with an adjudicator, an error cascade, code checked while it is written) with a live local model: `docs/walkthroughs/README.md`.
- The full public API: `docs/api.md`.
- Evolving event schemas without breaking old records: `docs/schema-evolution.md`.
- A custom LLM backend: implement `Responder` (`from substrate_language_models.model_call import Responder`).
