# Deck: context, and the closing cards; cards 091–110

Form §4 and §5, §6 and §7 in the group's files, then the closing cards. The searches ran at `0e1cd2a3`, whose source is that of `67ae74b2`. Every source file and test of the group was read in full, and every card of `events` (001 to 040) and cards 054, 057, 058, 059 and 063 of `readers`. Cards 111–120 are unused.

## Concerns

- One context: `Ctx`. `TriggerContext` goes, and `Join` keeps one pair of methods (§4).
- The Topology builds its own description, and `run_manifest.py` goes (§5).
- The prefix `"substrate."` read from `event/kinds.py` (§6), and no `Any` in a signature (§7), in the group's files.
- The closing cards: the two findings left in files of `readers`, `ANN401` in `pyproject.toml`, and the registry of `process/WORKING_AGREEMENT.md`.

## Searches

`git grep -E` on this machine does not read `\b`, so `-P` is used.

### S1. The raw context

`git grep -nP 'TriggerContext' -- src tests docs/api.md`

```
src/substrate/bus/bus.py:31:from ..trigger.context import TriggerContext
src/substrate/bus/bus.py:175:        context = TriggerContext(
src/substrate/runtime/trigger_firing.py:16:from ..trigger.context import TriggerContext
src/substrate/runtime/trigger_firing.py:68:    def evaluate(self, event: Event, context: TriggerContext) -> None:
src/substrate/topology/join.py:13:from ..trigger.context import Ctx, TriggerContext
src/substrate/topology/join.py:41:    def group(self, ctx: TriggerContext) -> list[Any]:
src/substrate/topology/join.py:44:    def ready(self, ctx: TriggerContext) -> bool:
src/substrate/topology/registration.py:18:from ..trigger.context import TriggerContext
src/substrate/topology/registration.py:47:    predicate: Callable[[TriggerContext], bool]
src/substrate/topology/registration.py:49:    input_builder: Callable[[TriggerContext], Any]
src/substrate/trigger/__init__.py:6:from .context import Ctx, TriggerContext
src/substrate/trigger/__init__.py:32:    "TriggerContext",
src/substrate/trigger/context.py:21:class TriggerContext:
tests/topology/test_typed_topology.py:75:    "Logical", "WallClock", "Cooldown", "FiringPolicy", "TriggerContext", "TriggerId",
tests/topology/test_typed_topology.py:77:owners = {"Ctx": context, "TriggerContext": context, "Predicate": predicate}
```

### S2. Where a Ctx is built

`git grep -nP '\bCtx\(' -- src tests docs/api.md`

```
tests/topology/test_joins.py:72:    assert not j.ready_in(Ctx(_raw(items, items[-1]), Verdict))
tests/topology/test_joins.py:74:    assert j.ready_in(Ctx(_raw(items, items[-1]), Verdict))
tests/topology/test_joins.py:84:    assert j.group_in(Ctx(_raw(items, items[4]), Verdict)) == [items[0], items[2], items[4]]
tests/topology/test_joins.py:98:    assert j.group_in(Ctx(context, dict)) == items
```

`topology/definition.py:248` builds one as `_Ctx(raw, on)`, which `\b` hides; it was found by reading.

### S3. The second pair of Join methods

`git grep -nP '\b(group|ready)_in\b' -- src tests docs/api.md`

```
docs/api.md:223
src/substrate/examples/code_evolution.py:258
src/substrate/examples/research_sweep.py:204,205
src/substrate/topologies/best_of_n/topology.py:139,142
src/substrate/topologies/code_review/topology.py:142,143
src/substrate/topology/join.py:47,50,51
tests/topology/test_joins.py:72,74,84,98
```

Paths and line numbers only.

### S4. The description

`git grep -nP 'run_manifest' -- src tests docs/api.md`

```
src/substrate/runtime/execution.py:27:from .run_manifest import run_manifest
src/substrate/runtime/execution.py:201:        manifest = run_manifest(
src/substrate/runtime/execution.py:223:            manifest = run_manifest(
src/substrate/runtime/run_manifest.py:25:def run_manifest(
tests/record/test_topology_manifest.py:33:async def test_fresh_run_manifest_initial_producers_equal_topology_initial(
```

The last is a test's name and does not name the module.

Who a Runtime may be given: `git grep -nP 'def to_registration'` over both repositories gives `topology/definition.py:102`, the Protocol at `registration.py:88`, and `tests/cli/test_command_line.py:373`, a class only `substrate validate` reads.

### S5. The prefix

`git grep -nP '"substrate\.(?![A-Z*])' -- src`, in the group's files: `topology/definition.py:212`.

### S6. `Any` in signatures

`uv run --locked --extra dev --python 3.12 ruff check --select ANN401 --output-format concise src/substrate/topology src/substrate/trigger`

```
src/substrate/topology/definition.py:174:27 start
src/substrate/topology/definition.py:174:35 _fixed_factory
src/substrate/topology/definition.py:176:23 _factory
src/substrate/topology/definition.py:196:53 _factory
src/substrate/topology/definition.py:245:15 f
src/substrate/topology/definition.py:245:33 _lower
src/substrate/topology/definition.py:247:19 raw
src/substrate/topology/definition.py:247:27 call
src/substrate/topology/definition.py:253:31 f
src/substrate/topology/definition.py:253:71 _lower_transform
src/substrate/topology/definition.py:255:21 event
src/substrate/topology/definition.py:255:29 call
src/substrate/trigger/context.py:28:29 raw
```

and `runtime/run_manifest.py:38:25,38:33`, which go with the file. The four of `bus.py` and the four of `execution.py` are carded by `events`.

### S7. Callers in substrate-ui

`git grep -nP '\.(predicate|input_builder)\b|\bTriggerContext\b|\b(group|ready)_in\b|\bCtx\(|\bRegistrable\b|def to_registration|\bJoin\(|\brun_manifest\b' -- '*.py'`, outside `process/`:

```
tests/orchestration/session/test_scripted_session_declaration.py:47:    return t.predicate(ctx), (t.input_builder(ctx) if t.predicate(ctx) else None)  # type: ignore[arg-type]
```

### S8. Who patches, replaces or reads a member the cards change

Over `src`, `tests`, `research`, `scripts` and the whole of substrate-ui outside `process/` and `_deprecated/`, `git grep -nP` was run for two things:

- every function, method, field and class whose signature or type a card changes, private ones included: `_resume_bootstrap`, `_bootstrap`, `_run_name`, `evaluate_triggers`, `_firing`, `Firing`, `_fixed_factory`, `_producer_kind_reg`, `_lower`, `_lower_transform`, `_wire_kind`, `_on_kinds`, `TriggerReg`, `ProducerKindReg`, `RouteReg`, `Registrable`, `TriggerContext`, `_raw`, `Ctx(`, `.predicate`, `.input_builder`, `describe(`, `run_manifest`, `resolve_blob_payload`;
- every `setattr(`, and every assignment to an attribute of `Runtime`, `Bus`, `Topology`, `Firing`, `Join`, `Ctx` or `RecordWriter`.

One place replaces a member the cards change: `testing_support/runtime_faults.py:31–37`, `Runtime._resume_bootstrap` with its old arguments (110). In substrate-ui, S7's test is the only reader. Its tests that put a class in the place of `Runtime` stand in for `run`, whose signature does not change, and `test_lazy_turn_index.py:86` wraps `resolve_blob_payload`, whose arguments do not change.

## Every instance and its card

| Instance | Card |
| --- | --- |
| S1 `trigger/context.py` | 091, 100 |
| S1 `topology/join.py` | 092 |
| S1 `topology/registration.py` | 096, 098 |
| S1 `bus/bus.py`, `runtime/trigger_firing.py` | 097 |
| S1 `trigger/__init__.py`, `test_typed_topology.py` | 099 |
| S2 `test_joins.py` | 091, 092 |
| S2 `definition.py:248` | 096, 098 |
| S3 `test_joins.py`, `join.py` | 092, 095 |
| S3 the two examples | 093 |
| S3 the two topologies | 094 |
| S3 `docs/api.md:223` | 095 |
| S4 `execution.py` | 103 |
| S4 `run_manifest.py` | 104 |
| S5 | 101 |
| S6 `definition.py:245,247` | 098 |
| S6 the rest of `definition.py` | 101 |
| S6 `context.py` | 091 |
| S6 `run_manifest.py` | 104 |
| S7 | 109 |
| S8 `testing_support/runtime_faults.py` | 110 |
| `record/record_reader.py`, the return type of `resolve_blob_payload`, and `docs/api.md:424` | 105 |
| `view/definition.py:22` | 106 |
| gate 4 | 107 |
| the registry | 108 |

## Every file of the group and its cards

A file is finished by the last card named.

| File | Cards |
| --- | --- |
| `bus/bus.py` | 097 |
| `runtime/execution.py` | 103 |
| `runtime/run_manifest.py` | 104, deleted |
| `runtime/trigger_firing.py` | 097 |
| `topology/__init__.py` | none: it names `Join`, `Registrable` and `TriggerReg`, all of which stay, and `ruff check --select ANN401` finds nothing in it |
| `topology/definition.py` | 096, 098, 101, 102 |
| `topology/join.py` | 092, 095 |
| `topology/registration.py` | 096, 098, 103; line 36 is card 059 of `readers` |
| `trigger/__init__.py` | 099 |
| `trigger/context.py` | 091, 100 |
| `examples/code_evolution.py`, `examples/research_sweep.py` | 093 |
| `topologies/best_of_n/topology.py`, `topologies/code_review/topology.py` | 094 |
| `testing_support/runtime_faults.py` | 110 |
| `record/record_reader.py` | 105 |
| `view/definition.py` | 106 |
| `pyproject.toml` | 107 |
| `docs/api.md` | 095, 104, 105 |
| `process/WORKING_AGREEMENT.md` | 108 |

| Test | Cards |
| --- | --- |
| `tests/topology/test_joins.py` | 091, 092 |
| `tests/topology/test_typed_topology.py` | 099 |
| `tests/topology/test_describe.py`, new | 102 |
| substrate-ui `tests/orchestration/session/test_scripted_session_declaration.py` | 109 |

## Order

**091 to 102 by number, then 110, 103 and 104, after the substrate cards of `events`. Then `readers`, 051 to 064, is merged. Then 105 to 108 by number. Last, in `../substrate-ui`, 038, 041, 042 and 039 of `events` and then 109.**

| Card | What it does | Depends on |
| --- | --- | --- |
| 091 | `Ctx` is built from the event, the Views and the staged messages | none |
| 092 | `Join.group` and `ready` take a `Ctx` | 091 |
| 093 | two examples call them | 092 |
| 094 | two topologies call them | 092 |
| 095 | `group_in` and `ready_in` go | 093, 094 |
| 096 | `TriggerReg` gains `on` | 091 |
| 097 | `Firing` builds one `Ctx` for each Trigger | 091, 096; 024, 030 |
| 098 | a registered Trigger holds its own `when` and `input` | 096, 097 |
| 099 | the face of `trigger/` names one context | 097, 098 |
| 100 | `TriggerContext` goes | 099 |
| 101 | the registration of a Producer and a Route names its types | 098 |
| 102 | `Topology.describe` | 101; 002 |
| 110 | holding a resumed run's start passes on its arguments | none |
| 103 | the Runtime builds `RunStarted` from it | 098, 102, 110; 028 |
| 104 | `run_manifest.py` goes | 103 |
| 105 | `resolve_blob_payload` returns `object` | 016, 020, 054 |
| 106 | `ViewShape.value` returns `object` | 100; 017 |
| 107 | `ANN401` is on | every card that takes a finding |
| 108 | the registry names what moved | 104, 106, 064, and all of `events` |
| 109 | substrate-ui's declaration test builds a `Ctx` | 098, 100; 038, 041, 042, 039 |

### The parallel changes, and the card that ends each

| What stands for a time | Begins | Ends |
| --- | --- | --- |
| `Ctx` takes a `TriggerContext` as its first argument | 091 | 100 |
| `group_in` and `ready_in` beside `group` and `ready` | 092 | 095 |
| a registered Predicate and input take either context | 096 | 098 |
| `describe` beside `run_manifest` | 102 | 104 |

## Cross-package

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`: one line of the tree, card 104.
- `docs/api.md`: this group changes lines 29, 223 and 424; card 063 of `readers` changes 229–233 and 440, card 017 of `events` line 504.
- `topology/registration.py:36` is card 059's. No card here quotes it.
- `topology/definition.py` names no `ProducerShape`, which card 059 makes generic, so cards 101 and 102 hold before and after the merge.
- The commit hook of substrate-ui counts abbreviated names over both repositories. No card here adds one: every name the new code of cards 091 to 104, 109 and 110 declares was read against `scripts/abbreviations.json`. The two new names that came near it are written out, `positional` and `named` in card 110, and `__doc__` is not used in card 102.
- substrate-ui's `test_scripted_session_declaration.py` fails from card 091 until card 109.

## Open points

None. The form as of `f52d83e5` names substrate-ui's `test_scripted_session_declaration.py` in §4 as the second test that builds a context, and gate 6 lets it change; card 109 changes it.

## What differs from today, in cases neither repository has

- A Trigger declared with `on=()` raised `IndexError` in `to_registration`; it raises the `RegistrationError` that was written for an empty subscription (096).
- A Producer whose `state` returns a body without a `__qualname__` was recorded as `_producer_kind_reg.<locals>._factory`, the name of a helper; it is recorded as `_fixed_factory.<locals>._factory`, as such a body without `state` is today (101).

## Settlements

- The name of a Producer in the description is the `__qualname__` of the registered factory, which is set to that of the body it returns. Ground: form §5, the body is already built and recorded under its name; the values in a record do not change, for a body with a name or without one.
- `Topology.describe` records `schema_version` 1 for a Producer that emits nothing. Ground: form, "What does not change"; `run_manifest` did.
- `Topology.termination` is typed `TerminationPolicy | None`. Ground: rule 16; `describe` and `to_registration` read one function that returns the policy, and `mypy`'s `warn_return_any` refuses it while the field is `Any`.
- The Bus passes its mappings without the read-only wrapper. Ground: a `Ctx` keeps them to itself.
- `Firing.evaluate` changes in its signature and one line. Ground: the form leaves `Firing` to pass 3.
- `docs/api.md` names `describe` in the entry `Topology` (104). Ground: it is a public method, and the `Registrable` Protocol asks for it.
- Card 108 changes the rows of the registry for all three groups. Ground: `CHUNKS.md`, the closing cards.

## Not changed, and named here

`docs/specs/technical_spec/draft6.md:887,888` write `TriggerContext[E]` in the specification's sketch of a Trigger. Gate 1 searches `src/substrate` only, and the form does not change the specification.
