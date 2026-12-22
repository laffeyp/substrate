---
id: 132
status: pending
phase: 6
pass_kind: docs
---

# Sprint 132 — draft6 §16 public API matches the code

## scope

`docs/specs/technical_spec/draft6.md` §16 normative signatures describe the package-root API after pass 6: no `Subscription`, `ContextBody`, `Fragment`, `Topology.external`, `Topology.baseline`, or `as_fragment`; `Body` and `Producer` only; `View` with `on` / `fold`; `Predicate`; `Topology` with `includes`; `Topology.run` / `Topology.resume`; `Runtime.run` on a held instance.

## prerequisites

- 131

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-6/T0.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, pass 6 specs list
- `docs/api.md`
- `src/substrate/event/event.py`
- `src/substrate/producer/producer.py`
- `src/substrate/view/view.py`
- `src/substrate/predicate/predicate.py`
- `src/substrate/trigger/trigger.py`
- `src/substrate/trigger/context.py`
- `src/substrate/route/route.py`
- `src/substrate/topology/topology.py`
- `src/substrate/topology/runtime.py`
- `src/substrate/topology/run_result.py`
- `src/substrate/producer/input_producer.py`
- `docs/specs/technical_spec/draft6.md`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- files under `context_files`

### Invariants

- Only `docs/specs/technical_spec/draft6.md` changes.

## artifact contract

### Files created

- none

### Files modified

- `docs/specs/technical_spec/draft6.md`

### Edits

Replace the entire fenced `python` block under **## 16. Public API** (from `# ── data ──` through the closing ``` before "The public surface is deliberately small") with:

````markdown
```python
# ── data ────────────────────────────────────────────────────────────────────
class ProducerRef(Struct, frozen=True):
    kind: str
    instance: str
    parent: str | None = None

class Event(Struct, frozen=True):
    seq: int
    kind: str
    schema: str
    producer: ProducerRef | None
    t: float
    payload: Any

class BlobRef(Struct, frozen=True):
    sha256: str
    bytes: int

# ── topology authoring ───────────────────────────────────────────────────────
class Body[In, Out](Protocol):
    def __call__(self, input: In, /) -> AsyncIterator[Out]: ...

class Producer[In, Out]:
    body: Body[In, Out]
    emits: tuple[type[Struct], ...]
    key: object = None
    deterministic: bool = False
    name: StrEnum | None = None
    namespace: str | None = None
    state: Callable[[], Body[In, Out]] | None = None
    budget: Budget | None = None
    author_version: str | None = None
    schema_version: int = 1
    # kind derives from body / name / key / namespace

class View[T]:
    name: ViewName
    make: Callable[[], Any]
    decode: Callable[[Any], T]
    namespace: str | None = None
    on: type[Struct] | Producer[..., ...] | tuple[Source, ...] = ()
    fold: Callable[[Any, Event], Any] | None = None
    deterministic: bool = True
  # kinds and producers are derived from on (or from an inner projection when on is empty)
    def update(self, event: Event) -> None: ...
    def value(self) -> T: ...
    def for_new_run(self) -> View[T]: ...

class Predicate[C]:
    rule: Callable[[C], bool]
    def __call__(self, context: C) -> bool: ...

class Trigger[E, In]:
    on: type[E] | tuple[type[Any], ...]
    start: Producer[In, Any]
    input: Callable[[Ctx[E]], In]
    when: Callable[[Ctx[E]], bool] = always
    policy: FiringPolicy | None = None
    cooldown: Cooldown | None = None

class Route[E, S]:
    on: type[E] | tuple[type[Any], ...]
    into: Slot[S]
    transform: Callable[[E], S]

class Initial[In]:
    producer: Producer[In, Any]
    input: In

class Topology:
    producers: tuple[Producer[Any, Any], ...] = ()
    views: tuple[View[Any], ...] = ()
    triggers: tuple[Trigger[Any, Any], ...] = ()
    routes: tuple[Route[Any, Any], ...] = ()
    initial: tuple[Initial[Any], ...] = ()
    termination: TerminationPolicy | None = None
    includes: tuple[Topology, ...] = ()   # merges parts from included topologies; not their initial / termination
    bus: Bus                             # built in __init__; never passed in
    async def run(self, record_root: Path | str, *, name: str | None = None,
                  persistent: bool = False, **options: Unpack[RunOptions]) -> RunResult: ...
    async def resume(self, record_root: Path | str, initial: Initial[Any],
                     **options: Unpack[RunOptions]) -> RunResult: ...
    def namespaced(self, member: Enum) -> Topology: ...
    def validate(self) -> None: ...
    def bodies_for_run(self) -> dict[str, Body[Any, Any]]: ...
    def manifest(self, bodies: Mapping[str, Body[Any, Any]]) -> TopologyManifest: ...

def input_producer[Out: Struct](*emits: type[Out], name: StrEnum | None = None) -> Producer[Out, Out]: ...
def topology_producer[In, Out](topology: Topology, exports: tuple[Export[Any, Out], ...], *,
    record_root: Callable[[In], Path | str], ...) -> TopologyProducer[In, Out]: ...

# ── execution ───────────────────────────────────────────────────────────────
class RunResult(Struct, frozen=True):
    run_id: str
    record_root: str
    status: RunStatus
    final_event: Event | None
    elapsed_seconds: float
    finalisation_payload: Any | None

class Runtime:
    def __init__(self, record_root: Path, *, persistent: bool = False,
                 fsync: FsyncPolicy = Interval(100), admission: int = 1024,
                 budget_us: int = 100, hysteresis_k: int = 3,
                 writer_stats: bool = False, diagnostics: bool = False): ...
    async def run(self, topology: Topology, *, name: str | None = None) -> RunResult:
        """Starts a run on this already-constructed Runtime. `Topology.run` is the usual entry."""
    async def resume_with(self, topology: Topology, initial: Initial[Any]) -> RunResult: ...
    def start_producer(self, initial: Initial[Any]) -> str: ...
    def cancel_producer(self, instance: str, *, cause: str = "external", caller: str | None = None) -> dict[str, Any] | None: ...

def append_input(record_root: Path | str, initial: Initial[Any]) -> int: ...
def current_record_root() -> Path | None: ...

# ── records ─────────────────────────────────────────────────────────────────
class Record:
    @classmethod
    def open(cls, root: Path) -> Record: ...
    def topology(self) -> TopologyManifest: ...
    def events(self) -> Iterator[Event]: ...
    def explain(self, producer: str) -> Explanation: ...
    def trace_ancestry(self, producer: str) -> tuple[Explanation, ...]: ...
    def view_at(self, seq: int, view: View) -> Any: ...
    def decisions_between(self, a: int, b: int) -> tuple[Event, ...]: ...
    def first_divergence(self, other: Record) -> Divergence | None: ...
    def raw(self) -> Iterator[dict[str, Any]]: ...

def attach(root: Path, *, poll_ms: int = 100) -> LiveRecord: ...
def replay(record: Record, level: Literal["1","2","3a","3b"]) -> ReplayResult: ...
def assert_event(rec, kind: str, **partial) -> Event: ...
def assert_no_event(rec, kind: str, **partial) -> None: ...
def assert_sequence(rec, kinds: Sequence[str]) -> tuple[Event, ...]: ...
```
````

Leave the paragraph **"The public surface is deliberately small."** and the rest of §16 unchanged.

### Content assertions

- `git grep -n 'class Subscription' docs/specs/technical_spec/draft6.md` exits 1
- `git grep -n 'ContextBody' docs/specs/technical_spec/draft6.md` exits 1
- `git grep -n 'class Fragment' docs/specs/technical_spec/draft6.md` exits 1
- `git grep -n 'as_fragment' docs/specs/technical_spec/draft6.md` exits 1
- `git grep -n 'external: tuple' docs/specs/technical_spec/draft6.md` exits 1
- `git grep -n 'baseline: Any' docs/specs/technical_spec/draft6.md` exits 1
- `git grep -n 'async def run(self, record_root' docs/specs/technical_spec/draft6.md` exits 0
- `git grep -n 'def input_producer' docs/specs/technical_spec/draft6.md` exits 0
- `git grep -n 'class Predicate' docs/specs/technical_spec/draft6.md` exits 0

### Command exit codes

- none (Markdown only)

## observation contract

- omitted

## done criteria

§16 lists only forms the library exports after pass 6, with `Topology.run` and held `Runtime.run` both named.

## notes

Uses existing modules: `producer.producer.Body`, `view.view.View`, `predicate.predicate.Predicate`, `topology.topology.Topology`, `topology.runtime.Runtime`, `producer.input_producer`, `producer.topology_producer`, `topology.at_rest.append_input` (named in signatures).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context files include every modified source the API names.
- [x] Signal contract: none — behavior-preserving.
- [x] Gradable assertions.
- [x] One file, one concept.