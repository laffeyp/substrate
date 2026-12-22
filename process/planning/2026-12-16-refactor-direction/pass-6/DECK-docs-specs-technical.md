# Deck: docs-specs-technical, cards 131–160

The group is the 2 files `CHUNKS.md` lists under "docs-specs-technical", all in substrate. The cards are written against substrate `28293b028699a7db3a0574d8cacfc354aff6256b` and substrate-ui `f188eacc`. Cards of this block that remain unused stay unused.

## Concerns from the plan (pass 6)

- technical §16: remove `Subscription`, `Fragment`, `Topology.as_fragment`, `Topology.external`; `Topology.run` is the way to run a topology, and `Runtime.run` is the start of a Runtime constructed to reach a live run; remove `ContextBody` from the vocabulary; match `Body`, `Producer`, `View`, `Predicate`, `Trigger`, `Topology`, `includes`, `input_producer`, `topology_producer`
- technical §6.5: dispatch index from each part's `kinds` / `producers`, not a separate `Subscription` struct
- technical §3.4: on-disk frame is the `Event` shape; no separate envelope type in the API
- technical §20: `topology_producer` and `Export`, not embedded-runtime factory prose
- technical §7 / §16: `Topology.baseline` gone; `RunStarted.baseline` remains on records that hold it; baseline for new runs is not duplicated on `Topology`
- kernel v17 decision 5: `Predicate` class, not bare host-language callables

## Inventory

### Search: deprecated public forms in the two specs

Command (substrate `28293b0`):

```text
git grep -nE 'Runtime\.run\(|TopologyBuilder|Fragment|as_fragment|ContextBody|class Subscription|external: tuple|Topology\.baseline|embedded substrate is a Producer whose factory|host-language callable' docs/specs/technical_spec/draft6.md docs/specs/kernel_spec/v17.md
```

Output:

```text
docs/specs/kernel_spec/v17.md:373:host-language callable.
docs/specs/kernel_spec/v17.md:1011:5. **Predicate language.** Host-language callables.
docs/specs/technical_spec/draft6.md:20:`Runtime.run(topology: Topology)`, not a factory function executed
docs/specs/technical_spec/draft6.md:21:against a `TopologyBuilder`
docs/specs/technical_spec/draft6.md:188:A run begins when `Runtime.run(topology)`
docs/specs/technical_spec/draft6.md:860:class Subscription(Struct, frozen=True):
docs/specs/technical_spec/draft6.md:870:class ContextBody[In, Out](Protocol):
docs/specs/technical_spec/draft6.md:901:class Fragment(Struct, frozen=True):
docs/specs/technical_spec/draft6.md:917:    def as_fragment(self) -> Fragment:
docs/specs/technical_spec/draft6.md:915:    baseline: Any | None = None
docs/specs/technical_spec/draft6.md:916:    external: tuple[type[Struct], ...] = ()
docs/specs/technical_spec/draft6.md:1033:An embedded substrate is a Producer whose factory constructs an
docs/specs/technical_spec/draft6.md:1201:  validated `Topology` declaration run by `Runtime.run(topology:
```

### Instances (path, line, what is there)

| Path | Lines | Instance |
| --- | --- | --- |
| `docs/specs/technical_spec/draft6.md` | 17–33, 188–189, 1199–1211 | `Runtime.run(topology)` and `TopologyBuilder` as the authoring/run story |
| `docs/specs/technical_spec/draft6.md` | 305–323 | §3.4 "envelope" without tying it to `Event` |
| `docs/specs/technical_spec/draft6.md` | 520–522, 588–595 | "subscription index" as a separate structure |
| `docs/specs/technical_spec/draft6.md` | 624 | §7 example `baseline` inside `RunStarted` (stays on disk; `Topology` must not supply a duplicate field) |
| `docs/specs/technical_spec/draft6.md` | 848–957 | §16 API: `Subscription`, `ContextBody`, `Fragment`, `external`, `baseline`, `as_fragment`, callable-only `when` |
| `docs/specs/technical_spec/draft6.md` | 1031–1048 | §20 embedded factory narrative |
| `docs/specs/kernel_spec/v17.md` | 370–376 | Predicate as "host-language callable" |
| `docs/specs/kernel_spec/v17.md` | 1011–1013 | Decision 5: host-language callables |

### Code facts (read in full for card text)

- `docs/api.md` — public run and composition wording after pass 5
- `src/substrate/event/event.py` — `Event`, `ProducerRef`
- `src/substrate/producer/producer.py` — `Body`, `Producer`
- `src/substrate/view/view.py` — `View` with `on` / `fold`
- `src/substrate/predicate/predicate.py` — `Predicate`
- `src/substrate/trigger/trigger.py` — `Trigger`, `Ctx`
- `src/substrate/route/route.py` — `Route`, `Slot`
- `src/substrate/topology/topology.py` — `Topology`, `Initial`, `includes`
- `src/substrate/topology/runtime.py` — `Runtime.run` on a held runtime
- `src/substrate/bus/dispatch.py` — `Dispatch`
- `src/substrate/producer/topology_producer.py` — `topology_producer`, `Export`
- `src/substrate/producer/input_producer.py` — `input_producer`
- `src/substrate/topology/at_rest.py` — `append_input`
- `process/planning/2026-12-16-refactor-direction/pass-6/T0.md` — `Runtime.run` stays; baseline homes

### Cross-package

None. No file outside this group is modified. The specs are amended to describe the core after the `src` and `tests-*` groups delete deprecated modules (parallel stage 1 groups; no quoting of their cards on these paths).

### Gaps

None. The plan, `T0.md`, `FORM-substrate.md`, and `docs/api.md` fix every name and placement for these amendments.

## Card table

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 131 | draft6-run-entry-is-topology-run | docstring | draft6.md | none |
| 132 | draft6-section16-public-api | docstring | draft6.md | 131 |
| 133 | draft6-dispatch-not-subscription-struct | docstring | draft6.md | none |
| 134 | draft6-section34-event-on-disk | docstring | draft6.md | none |
| 135 | draft6-section20-topology-producer | docstring | draft6.md | none |
| 136 | draft6-runstarted-baseline-without-topology-field | docstring | draft6.md | 132 |
| 137 | kernel-v17-predicate-class-decision-5 | docstring | v17.md | none |

## Coverage

| Instance | Card |
| --- | --- |
| draft6 Runtime.run / TopologyBuilder prose | 131 |
| draft6 §16 deprecated API | 132 |
| draft6 §6.5 / §6.2 subscription index | 133 |
| draft6 §3.4 envelope | 134 |
| draft6 §20 embedded factory | 135 |
| draft6 Topology.baseline in §16; §7 note | 136 |
| v17 Predicate callable / decision 5 | 137 |

Cards 138–160 unused.