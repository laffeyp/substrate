---
id: 078
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 078 — the public API names the new forms of the parts

## scope

`substrate/__init__.py` exports the four new standard Views, `InstanceCounts` and the two renamed errors, and takes every name of `producer/`, `view/` and `predicate/` from its new module. `docs/api.md` describes the View, the Predicate and the standard Views in their new forms, and marks each old form deprecated.

## prerequisites

- 015 (changes both files)
- 062 (renames the errors)
- 067, 073, 074 (the Predicate)
- 069, 070 (move `Budget` and `Cap` to the Producer, and put them in the face of `producer/`)
- 071, 072 (the standard Views, and `view_at` with a View)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/__init__.py`
- `docs/api.md`
- `tests/test_public_api.py`
- `src/substrate/view/view.py`
- `src/substrate/view/standard.py`
- `src/substrate/predicate/predicate.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `substrate.__all__` loses no name.
- `tests/test_public_api.py` holds: the headings of `docs/api.md` and `substrate.__all__` name the same API.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/__init__.py`
- `docs/api.md`

### Edits

Line numbers are those of the two files at `8a53e53c`, before card 015 and before this card's edits; no old block holds text that card 015 changes. At line 507 of `docs/api.md`, card 015 changes only the last sentence.

**`src/substrate/__init__.py`**, line 6. Old:

```python
from .producer.exceptions import EmbeddedRunFailed, InnerRootRequired
```

New:

```python
from .producer.exceptions import (
    EmbeddedRunFailed,
    EmbeddedRunFailedError,
    InnerRootRequired,
    InnerRootRequiredError,
)
```

**`src/substrate/__init__.py`**, lines 66–67. Old:

```python
from .producer.definition import Producer
from .topology.registration import Budget, Cap, Registration
```

New:

```python
from .producer.producer import Budget, Cap, Producer
from .topology.registration import Registration
```

**`src/substrate/__init__.py`**, lines 75–76. Old:

```python
from .view.definition import View, ViewName
from .predicate.definition import Predicate, completed
```

New:

```python
from .view.view import View, ViewName
from .predicate.predicate import Predicate, completed
```

**`src/substrate/__init__.py`**, lines 103–110. Old:

```python
from .view.standard import (
    BufferView,
    KindBuffer,
    KindCount,
    PerKindLatest,
    StartedCompletedCounts,
    kind_buffer,
)
```

New:

```python
from .view.standard import (
    BufferView,
    InstanceCounts,
    KindBuffer,
    KindCount,
    PerKindLatest,
    StartedCompletedCounts,
    kind_buffer,
    kind_count,
    kind_latest,
    producer_buffer,
    started_completed_counts,
)
```

**`src/substrate/__init__.py`**, lines 148–154, in `__all__`. Old:

```python
    "BufferView",
    "KindBuffer",
    "KindCount",
    "PerKindLatest",
    "StartedCompletedCounts",
    "kind_buffer",
    "Join",
```

New:

```python
    "BufferView",
    "InstanceCounts",
    "KindBuffer",
    "KindCount",
    "PerKindLatest",
    "StartedCompletedCounts",
    "kind_buffer",
    "kind_count",
    "kind_latest",
    "producer_buffer",
    "started_completed_counts",
    "Join",
```

**`src/substrate/__init__.py`**, lines 223–227, in `__all__`. Old:

```python
    "EmbeddedRunFailed",
    "FrameTooLargeError",
    "FsyncError",
    "InnerRootRequired",
    "InputTypeError",
```

New:

```python
    "EmbeddedRunFailed",
    "EmbeddedRunFailedError",
    "FrameTooLargeError",
    "FsyncError",
    "InnerRootRequired",
    "InnerRootRequiredError",
    "InputTypeError",
```

**`docs/api.md`**, lines 68–82, the sections of the View and the Predicate. Old:

````
### `View`

```python
View(name, make, decode, namespace=None)
```

A declaration-side handle on a projection of the Bus: its derived name, a factory that makes a fresh projection per run, and a `decode` that types what its value returns. A Predicate reads a View with `ctx[view]`. `kind_buffer` makes one; the standard View classes below are what `make` returns for the common cases.

### `Predicate`

```python
type Predicate[E] = Callable[[Ctx[E]], bool]
```

The shape of a Trigger's `when` callback: it receives a `Ctx` (the event that fired the Trigger as `ctx.event`, its `seq` and `producer`, and View values through `ctx[view]`) and answers yes or no. `completed` builds one.
````

New:

````
### `View`

```python
View(name, make, decode, namespace=None, on=(), fold=None, deterministic=True)
```

A deterministic fold of events into one typed value. `on` says what the View listens to: event Struct types, Producers, or a tuple of either. `make()` gives the empty state, `fold(state, event)` the next state, and `decode(state)` the typed value. `update(event)` folds one event, `value()` gives the value, and `for_new_run()` gives the same View with nothing folded, which is how each run starts. A Predicate reads a View with `ctx[view]`. The functions under "Views" below make the common ones.

Deprecated: a View without `on` and `fold`, whose `make` returns a separate object with `subscription`, `update` and `value`, and `ViewShape` in `substrate.view`, the type of that object.

### `Predicate`

```python
Predicate(rule)
```

A rule over a context that answers yes or no. `rule` is a function of that context: for a Trigger's `when` a `Ctx` (the event that fired the Trigger as `ctx.event`, its `seq` and `producer`, and View values through `ctx[view]`), for a TerminationPolicy the term context. Predicates combine with `&` (and), `|` (or) and `~` (not). A Predicate takes its name from its rule, and the name goes into the id of the Trigger that uses it; a `lambda` and a combination have none. `completed` returns one.

Deprecated: a bare function as a Trigger's `when`.
````

**`docs/api.md`**, lines 169–207, the five standard View classes. Old:

````
### `BufferView`

```python
BufferView(producer)
```

The payloads of every event one Producer kind emitted, in order. Holds all of them for the run's lifetime, and `value()` copies the list, so a Predicate that scans it on each event costs time proportional to the history per event. Use `KindCount` or `PerKindLatest` for a high-volume kind.

### `KindBuffer`

```python
KindBuffer(kind)
```

The payloads of every event of one kind, whichever Producer kind emitted it. The same memory cost as `BufferView`. `kind_buffer` wraps it as a typed `View`.

### `KindCount`

```python
KindCount(kind)
```

The number of events of one kind. `value()` is an `int`.

### `PerKindLatest`

```python
PerKindLatest(kind)
```

The payload of the latest event of one kind, or `None` before the first.

### `StartedCompletedCounts`

```python
StartedCompletedCounts()
```

Per Producer kind, how many instances have started and how many have ended (completed, failed or cancelled). `value()` is a read-only mapping `{"started": {kind: n}, "ended": {kind: n}}`. It is the basis of progress-gating Predicates: a cohort has finished when `ended` meets `started`.

### `kind_buffer`

```python
kind_buffer(of, name=None) -> View[tuple[E, ...]]
```

A `View` over every event of the Struct type `of`, decoded to a tuple of that Struct. The View's name derives from the kind (`kind-buffer-candidate`) unless `name` pins it. The same memory cost as `KindBuffer`.
````

New:

````
### `kind_buffer`

```python
kind_buffer(of, name=None) -> View[tuple[E, ...]]
```

Every event of the Struct type `of`, in order, decoded to a tuple of that Struct. It holds all of them for the run's lifetime and decodes them at each read, so a Predicate that reads it on each event costs time proportional to the history per event. Use `kind_count` or `kind_latest` for a high-volume kind. The View's name derives from the type (`kind-buffer-candidate`) unless `name` pins it, as for each View below.

### `kind_count`

```python
kind_count(of, name=None) -> View[int]
```

The number of events of the Struct type `of`.

### `kind_latest`

```python
kind_latest(of, name=None) -> View[E | None]
```

The latest event of the Struct type `of`, or `None` before the first.

### `producer_buffer`

```python
producer_buffer(producer, name=None) -> View[tuple[Out, ...]]
```

Every event the Producer `producer` emitted, in order, each decoded to its own Struct. The same memory and reading cost as `kind_buffer`.

### `started_completed_counts`

```python
started_completed_counts(name=None) -> View[InstanceCounts]
```

Per Producer kind, how many instances have started and how many have ended. It is the basis of progress-gating Predicates: a cohort has finished when `ended` meets `started`.

### `InstanceCounts`

```python
InstanceCounts(started, ended)
```

The value of `started_completed_counts`: two `Counter`s by Producer kind. An instance has ended when it completed, failed or was cancelled.

### `BufferView`

Deprecated: use `producer_buffer`. The projection class of the old `View` form that holds the payloads one Producer kind emitted.

### `KindBuffer`

Deprecated: use `kind_buffer`. The projection class of the old `View` form that holds the payloads of one kind.

### `KindCount`

Deprecated: use `kind_count`. The projection class of the old `View` form that counts the events of one kind.

### `PerKindLatest`

Deprecated: use `kind_latest`. The projection class of the old `View` form that holds the latest payload of one kind.

### `StartedCompletedCounts`

Deprecated: use `started_completed_counts`. The projection class of the old `View` form whose value is the mapping `{"started": {kind: n}, "ended": {kind: n}}`.
````

**`docs/api.md`**, lines 230–233, the section of `completed`. Old:

````
completed(producer) -> Callable[[TermContext], bool]
```

A condition over the `TermContext` that is true when a Producer completes.
````

New:

````
completed(producer) -> Predicate[TermContext]
```

A Predicate over the `TermContext` that is true when a Producer completes.
````

**`docs/api.md`**, line 307, in the middle of the line. Old:

```
if the inner run does not finalise normally (`EmbeddedRunFailed`)
```

New:

```
if the inner run does not finalise normally (`EmbeddedRunFailedError`)
```

**`docs/api.md`**, line 315, the end of the line. Old:

```
Omitting it raises `InnerRootRequired`.
```

New:

```
Omitting it raises `InnerRootRequiredError`.
```

**`docs/api.md`**, line 507, the beginning of the line. Old:

```
A View's value as observed at sequence `seq`: every matching event up to and including `seq` is folded into the given View instance (Level-1 replay, truncated), and its `value()` returned.
```

New:

```
A View's value as observed at sequence `seq`: every matching event up to and including `seq` is folded into a fresh copy of the given View (Level-1 replay, truncated), and its `value()` returned. A projection of the old form is folded into as it is.
```

**`docs/api.md`**, lines 606–612. Old:

```
### `Budget`

The resource caps of one Producer (`Producer(budget=...)`), each axis a `Cap` or `None`; defined in `substrate.topology.registration`.

### `Cap`

One ceiling in a `Budget`: a `limit` and the `reason` recorded when it is breached; defined in `substrate.topology.registration`.
```

New:

```
### `Budget`

The resource caps of one Producer (`Producer(budget=...)`), each axis a `Cap` or `None`; defined in `substrate.producer`.

### `Cap`

One ceiling in a `Budget`: a `limit` and the `reason` recorded when it is breached; defined in `substrate.producer`.
```

**`docs/api.md`**, line 688, the end of the line. Old:

```
Defined in `substrate.view.definition`.
```

New:

```
Defined in `substrate.view`.
```

**`docs/api.md`**, line 700. Old:

```
Every error on this page derives from `SubstrateError`. `InnerRootRequired` is also a `ValueError`, and `RecordNotAtRestError` is also a `RuntimeError`.
```

New:

```
Every error on this page derives from `SubstrateError`. `InnerRootRequiredError` is also a `ValueError`, and `RecordNotAtRestError` is also a `RuntimeError`.
```

**`docs/api.md`**, lines 718–720. Old:

```
### `EmbeddedRunFailed`

An embedded substrate's inner run did not finalise normally.
```

New:

```
### `EmbeddedRunFailed`

A deprecated alias of `EmbeddedRunFailedError`.

### `EmbeddedRunFailedError`

An embedded substrate's inner run did not finalise normally.
```

**`docs/api.md`**, lines 730–732. Old:

```
### `InnerRootRequired`

An embedded substrate's resolved input did not carry `inner_root`.
```

New:

```
### `InnerRootRequired`

A deprecated alias of `InnerRootRequiredError`.

### `InnerRootRequiredError`

An embedded substrate's resolved input did not carry `inner_root`.
```

### Content assertions

- `sh -c '! grep -nE "(producer|view|predicate)\.definition" src/substrate/__init__.py docs/api.md'`
- `sh -c 'test "$(grep -c "^Deprecated: " docs/api.md)" -eq 7'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate; raise SystemExit(not {'EmbeddedRunFailedError', 'InnerRootRequiredError', 'InstanceCounts', 'kind_count', 'kind_latest', 'producer_buffer', 'started_completed_counts'} <= set(substrate.__all__))"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_public_api.py tests/test_guides_import.py tests/test_exceptions.py tests/producer tests/view tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: the package states its public names.
- 6: the errors are re-exported from the package, under names that end in `Error`.

## done criteria

The new forms are public and documented, and the page marks every old form of this group deprecated.

## notes

The two files change in one card because `tests/test_public_api.py` compares them. An error is "a deprecated alias of" its new name, as in card 015; a class or a form that has a successor of another shape says "Deprecated: use".

`docs/tutorial.md:221-226` still shows `view_at` with `KindCount`. It works; the group `callers` moves it with the other users of the old View form.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
