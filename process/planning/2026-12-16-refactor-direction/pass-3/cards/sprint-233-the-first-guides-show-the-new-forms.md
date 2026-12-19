---
id: 233
status: pending
phase: 3
pass_kind: docs
---

# Sprint 233 — the tutorial and the topology guide show the new forms

## scope

`docs/tutorial.md` and `docs/adding-a-topology.md` run a Topology with `Topology.run`, gate a Trigger with a `Predicate`, fold a record into a `kind_count` View, and compose with `includes`. Neither shows a deprecated form.

## prerequisites

- 078, 158 (make the new forms public and mark the old ones)
- 154 (composes Topologies)
- 223, 224, 225 (make the best-of-N loop a Topology that `coding_flow` includes)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/tutorial.md`
- `docs/adding-a-topology.md`
- `docs/api.md`, "Topology", "Predicate" and "kind_count"
- `tests/test_guides_import.py`

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- The outputs the guides print stay true: no Producer kind, Trigger id or frame count changes.

## artifact contract

### Files created

- none

### Files modified

- `docs/tutorial.md`
- `docs/adding-a-topology.md`

### Edits

**`docs/tutorial.md`**, lines 26–27. Old:

```python
from substrate import Runtime, threshold_count
from substrate import Initial, Producer, Topology
```

New:

```python
from substrate import Initial, Producer, Topology, threshold_count
```

**`docs/tutorial.md`**, line 48. Old:

```python
    result = await Runtime("./runs/first").run(topology)
```

New:

```python
    result = await topology.run("./runs/first")
```

**`docs/tutorial.md`**, line 60. Old:

```
- `Topology(producers=..., views=..., triggers=..., routes=..., initial=..., termination=...)` is a frozen dataclass. Its constructor refuses a malformed topology before any run: two Producers deriving one kind, a Trigger starting a Producer not in `producers`, a Trigger or Route on a kind no Producer emits, no `initial`.
```

New:

```
- `Topology(producers=..., views=..., triggers=..., routes=..., initial=..., termination=...)` is a frozen dataclass. Its constructor refuses a malformed topology before any run: two Producers deriving one kind, a Trigger starting a Producer not in `producers`, a Trigger or Route on a kind no Producer emits. One without `initial` is a part for another topology to include, and cannot be run.
```

**`docs/tutorial.md`**, line 63. Old:

```
- `Runtime.run(topology)` takes the `Topology` itself. The declaration holds no run state, so one value runs many times.
```

New:

```
- `topology.run(record_root)` runs it into a fresh record. The declaration holds no run state, so one value runs many times.
```

**`docs/tutorial.md`**, line 103, in the middle of the line. Old:

```
and optionally `when` (a cheap boolean over the context, default always true)
```

New:

```
and optionally `when` (a `Predicate`, a cheap yes-or-no rule over the context, default always true)
```

**`docs/tutorial.md`**, lines 119–135. Old:

```python
from substrate import Once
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
            when=three_in,
```

New:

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
```

**`docs/tutorial.md`**, line 146, in the middle of the line. Old:

```
A named `when` function qualifies the Trigger's id (`doubler-three-in-on-count-reached`), which tells two Triggers on one event and Producer apart; a lambda adds no qualifier.
```

New:

```
A `Predicate` takes its name from its rule, and the name qualifies the Trigger's id (`doubler-three-in-on-count-reached`), which tells two Triggers on one event and Producer apart; a lambda adds no qualifier. Predicates combine with `&`, `|` and `~`.
```

**`docs/tutorial.md`**, line 221. Old:

```python
from substrate import read_record, explain_producer, narrate, view_at, KindCount
```

New:

```python
from substrate import read_record, explain_producer, narrate, view_at, kind_count
```

**`docs/tutorial.md`**, line 226. Old:

```python
count_at = view_at("./runs/first", 5, KindCount("CountReached"))  # a View's state as of seq 5
```

New:

```python
count_at = view_at("./runs/first", 5, kind_count(CountReached))  # a View's value as of seq 5
```

**`docs/adding-a-topology.md`**, line 9. Old:

```
A topology is one frozen dataclass, `substrate.declaration.Topology`, built from typed pieces:
```

New:

```
A topology is one frozen dataclass, `substrate.Topology`, built from typed pieces:
```

**`docs/adding-a-topology.md`**, line 20. Old:

```
`baseline` and `external` are optional: `baseline` is a dict recorded in `RunStarted`; `external` is the tuple of event Structs that arrive from outside the topology, so a Trigger may subscribe to a kind no Producer emits. A reusable bundle of Producers, Views, Triggers and Routes with no initials or termination is a `Fragment`; `topology.as_fragment()` extracts one, and `fragment.namespaced(member)` prefixes every piece name with a closed-enum value so two copies compose without colliding.
```

New:

```
`baseline` is optional, a dict recorded in `RunStarted`. Events that arrive from outside the topology come from a Producer as well: `input_producer(Message)` among the `producers` declares that a `Message` may come from outside. A reusable bundle of Producers, Views, Triggers and Routes is a `Topology` with no `initial`; `Topology(includes=(bundle,), ...)` takes its parts beside the topology's own, and `bundle.namespaced(member)` prefixes every piece name with a closed-enum value so two copies compose without colliding.
```

**`docs/adding-a-topology.md`**, line 22. Old:

```
`Runtime("./run").run(topology)` takes the value. The constructor validates it before any run and raises `ValueError` for two Producers deriving one kind, two Triggers deriving one id, a Trigger starting a Producer outside `producers`, a Trigger or Route on a kind nothing emits and `external` does not name, and an empty `initial`. The declaration holds no run state: each run mints fresh Views and firing policies, so one value runs many times.
```

New:

```
`await topology.run("./run")` runs the value. The constructor validates it before any run and raises `ValueError` for two Producers deriving one kind, two Triggers deriving one id, a Trigger starting a Producer outside `producers`, and a Trigger or Route on a kind nothing emits. A run of a topology with an empty `initial` is refused with a `RegistrationError`. The declaration holds no run state: each run folds fresh Views and counts its own firings, so one value runs many times.
```

**`docs/adding-a-topology.md`**, lines 33–36. Old:

```python
from substrate import (
    Initial,
    Once,
    Producer,
```

New:

```python
from substrate import (
    Initial,
    Once,
    Predicate,
    Producer,
```

**`docs/adding-a-topology.md`**, lines 102–104. Old:

```python
                start=summ,
                when=lambda c: len(c[notes]) >= 2,  # both reviewers in
                input=lambda c: Summarize(c[notes]),  # recorded; the Producer gets its own copy
```

New:

```python
                start=summ,
                when=Predicate(lambda c: len(c[notes]) >= 2),  # both reviewers in
                input=lambda c: Summarize(c[notes]),  # recorded; the Producer gets its own copy
```

**`docs/adding-a-topology.md`**, line 119, in the middle of the line. Old:

```
`on` pre-filters which events consult `when`, which keeps predicate evaluation cheap. `when` and `input` both take one `Ctx`, `c`.
```

New:

```
`on` pre-filters which events consult `when`, which keeps predicate evaluation cheap. `when` is a `Predicate`; its rule and `input` both take one `Ctx`, `c`.
```

**`docs/adding-a-topology.md`**, lines 181–183. Old:

```
- `src/substrate/__init__.py` — every public name: `Topology`, `Producer`, `View`, `Trigger`, `Route`, `Slot`, `Initial`, `Fragment` and their fields.
- `src/substrate/topologies/coding_flow/topology.py` — a `Topology` composed from `best_of_n_fragment`.
- `docs/api.md` — the full public surface: `Subscription`, the firing policies, the standard Views and policies, the record/inspection functions.
```

New:

```
- `src/substrate/__init__.py` — every public name: `Topology`, `Producer`, `View`, `Trigger`, `Route`, `Slot`, `Initial` and their fields.
- `src/substrate/topologies/coding_flow/topology.py` — a `Topology` that includes `best_of_n_topology`.
- `docs/api.md` — the full public surface: the firing policies, the standard Views and policies, the record/inspection functions.
```

### Content assertions

- `sh -c '! grep -nE "Runtime\(|Runtime\.run|KindCount|Fragment|as_fragment|Subscription|external" docs/tutorial.md docs/adding-a-topology.md'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/test_guides_import.py tests/test_public_api.py` returns 0

## observation contract

None; the card changes no code.

## rules

- 17: the guides use the words of the code.

## done criteria

Both guides show only forms that stay after pass 6.

## notes

`DECK-run.md` and `DECK-parts.md` name these guides for this group; `CHUNKS.md` lists only `docs/api.md`.

`when=three_in` and `when=Predicate(three_in)` give the same Trigger id, so the transcripts in the tutorial stay true. `substrate.declaration`, which line 9 of the second guide named, is no module of this library.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
