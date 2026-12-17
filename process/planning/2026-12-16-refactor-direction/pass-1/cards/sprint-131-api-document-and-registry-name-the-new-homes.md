# Sprint 131 — `docs/api.md` and the working agreement's canonical home registry name the homes pass 1 gives

```yaml
---
id: 131
status: pending
phase: 1
pass_kind: docs
---
```

Kind: retarget (docs). Written against substrate `bac064fc`. No card before this one changes either file.

## scope

Change the two places in `docs/api.md` that name `_support` (the paragraph on private modules, and the module `ViewName` is defined in), and the rows of the canonical home registry in `process/WORKING_AGREEMENT.md` whose home is a module chunk 1 moves (the firing policies, the standard Views, canonical encoding, `on_failure`, the limits, the kind vocabulary, the naming rule, composition, the Protocols, the typed declaration, `RegistrationError`, `RecordNotAtRestError`), plus the two other lines of that file that name such a home (`VOCAB_VERSION`'s module, and the encoding module in the rfc8785 bridge mapping), so each names where the thing is when pass 1 ends. The property to check: `docs/api.md` does not contain `_support`, keeps every `###` heading, and `tests/test_public_api.py` still passes; the registry names `substrate/trigger.py`, `substrate/view.py`, `substrate/encoding.py`, `substrate/producer.py`, `substrate/limits.py`, `substrate/event.py`, `substrate/names.py`, `substrate/embedded.py`, `substrate/predicate.py`, `substrate/topology/exceptions.py` and `substrate/runtime/exceptions.py`, and none of the eleven old homes it replaces.

## prerequisites

- 001–013 (the new homes), 049 (`embedded.py`), 125–128 (the part modules), 129 (`_support/` is gone)
- 130 (deck order: the documents move after the code they describe)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `docs/api.md` (780 lines)
- `process/WORKING_AGREEMENT.md` (413 lines)
- `tests/test_public_api.py` (27 lines; read only, not changed: it reads the `###` headings of `docs/api.md`)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the lines below change, each line for one line. `docs/api.md` keeps its 780 lines and every `###` heading (`tests/test_public_api.py` compares the backticked names in them with `substrate.__all__`). `process/WORKING_AGREEMENT.md` keeps its 413 lines.
- In the registry, only the "Canonical home (planned)" cell of each named row changes, except where a step below says a Notes cell changes too. No row is added or removed. Rows whose home this chunk does not move (`Event` at line 59, the lifecycle Structs at line 60, `Join` at line 82, the termination recipes at line 71, the record, run and examples rows) are not touched, though many name paths that earlier refactors left stale; those are outside this card's concern.
- `process/BLACKBOARD.md` is not touched.
- No source or test file changes. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `docs/api.md`
- `process/WORKING_AGREEMENT.md`

### Steps

1. In `docs/api.md`, change lines 12–13, the last two lines of the paragraph at lines 9–13. Lines 9–11 stay.

   Old:

```markdown
show their supported imports. `_support` and other private implementation modules are not
consumer APIs. See [source-path migration](architecture/public-api-migration.md).
```

   New:

```markdown
show their supported imports. Private implementation modules are not consumer APIs. See
[source-path migration](architecture/public-api-migration.md).
```

2. In the same file, change line 688, under `### \`ViewName\``.

   Old:

```markdown
A `NewType` over `str` for the derived name of a View (`kind-buffer-candidate`). Defined in `substrate._support.names`.
```

   New:

```markdown
A `NewType` over `str` for the derived name of a View (`kind-buffer-candidate`). Defined in `substrate.names`.
```

3. In `process/WORKING_AGREEMENT.md`, change line 61, the typed-declaration row: its home cell only.

   Old:

```markdown
| Typed topology declaration (`Body`/`ContextBody`, `Producer[In,Out]`, `View[T]`, `Predicate[E]`, `Ctx[E]`, `Trigger[E,In]`, `Route[E,S]`, `Slot[S]`, `Initial`, `Fragment`, `Topology`, the identifier `NewType`s) | `substrate/kernel/{producer,view,route,topology,trigger}.py` | The frozen typed declaration pieces, added beside the builder (card 365, refactor stage 3). `Topology.__call__` translates the declaration onto today's `TopologyBuilder`, so `Runtime.run(topology)` is unchanged; the declaration holds no run state. Not exported from `api.py` until each type is finished (stage 5+). |
```

   New:

```markdown
| Typed topology declaration (`Body`/`ContextBody`, `Producer[In,Out]`, `View[T]`, `Predicate[E]`, `Ctx[E]`, `Trigger[E,In]`, `Route[E,S]`, `Slot[S]`, `Initial`, `Fragment`, `Topology`, the identifier `NewType`s) | `substrate/{producer,view,predicate,trigger,route,names}.py`, `substrate/topology/definition.py` | The frozen typed declaration pieces, added beside the builder (card 365, refactor stage 3). `Topology.__call__` translates the declaration onto today's `TopologyBuilder`, so `Runtime.run(topology)` is unchanged; the declaration holds no run state. Not exported from `api.py` until each type is finished (stage 5+). |
```

4. In the same file, change line 63, the `Registration` row: its home cell only.

   Old:

```markdown
| `Registration` with `ProducerKindReg`, `TriggerReg`, `RouteReg`, `InitialReg`; `Budget`, `Cap`; `RegistrationError`; `Registrable` | `substrate/kernel/registration.py` | Hides the shape of the run structure the runtime drives (`Registration.external_kinds`: the wire names of the kinds the topology declares `external`, which `substrate validate` admits as Trigger and Route subscriptions; sprint 121); the kernel names the one method it calls as the `Registrable` Protocol because it sits below `declaration`. Writes no state (B12, sprint 104; the name registry went in B18). |
```

   New:

```markdown
| `Registration` with `ProducerKindReg`, `TriggerReg`, `RouteReg`, `InitialReg`; `Budget`, `Cap`; `RegistrationError`; `Registrable` | `substrate/topology/registration.py`; `RegistrationError` in `substrate/topology/exceptions.py` | Hides the shape of the run structure the runtime drives (`Registration.external_kinds`: the wire names of the kinds the topology declares `external`, which `substrate validate` admits as Trigger and Route subscriptions; sprint 121); the kernel names the one method it calls as the `Registrable` Protocol because it sits below `declaration`. Writes no state (B12, sprint 104; the name registry went in B18). |
```

5. In the same file, change lines 69–70: the home cell of each.

   Old:

```markdown
| Firing policies (`Once`, `PerEvent`, `PerKey`, `WhileTrue`), cooldowns (`Logical`, `WallClock`) | `substrate/kernel/trigger.py` | Tech §10. |
| Standard Views (`BufferView`, `KindBuffer`, `KindCount`, `PerKindLatest`, started/completed counts) and `kind_buffer` | `substrate/views.py` | F-VIEW-2. Each View writes its own fold (B4). |
```

   New:

```markdown
| Firing policies (`Once`, `PerEvent`, `PerKey`, `WhileTrue`), cooldowns (`Logical`, `WallClock`) | `substrate/trigger.py` | Tech §10. |
| Standard Views (`BufferView`, `KindBuffer`, `KindCount`, `PerKindLatest`, started/completed counts) and `kind_buffer` | `substrate/view.py` | F-VIEW-2. Each View writes its own fold (B4). |
```

6. In the same file, change line 72: its home cell.

   Old:

```markdown
| Canonical encoding (RFC 8785 pipeline, type whitelist, `B_hash`/`B_disk`) | `substrate/kernel/encoding.py` | Tech §4. |
```

   New:

```markdown
| Canonical encoding (RFC 8785 pipeline, type whitelist, `B_hash`/`B_disk`) | `substrate/encoding.py` | Tech §4. |
```

7. In the same file, change line 80, the locked-vocabulary row: in its Notes cell, the module of `VOCAB_VERSION` only.

   Old:

```markdown
| The locked vocabulary | `process/signals/current.json` (symlink to `0.8.json`; earlier versions kept as the record) | 0.8 adds `RunStarted.previous_run_id` and states the run boundary per run (V1, sprints 97 and 106). The emitted stamp, `kernel/kinds.VOCAB_VERSION`, is 0.8 (B9); a committed record that is only read keeps stamp 0.4. |
```

   New:

```markdown
| The locked vocabulary | `process/signals/current.json` (symlink to `0.8.json`; earlier versions kept as the record) | 0.8 adds `RunStarted.previous_run_id` and states the run boundary per run (V1, sprints 97 and 106). The emitted stamp, `event.VOCAB_VERSION`, is 0.8 (B9); a committed record that is only read keeps stamp 0.4. |
```

8. In the same file, change line 88, the `on_failure` row: its home cell, and the second sentence of its Notes cell, which names where the error types are.

   Old:

```markdown
| `on_failure` (the failure path: a body's exception becomes one declared event, catching `Exception` only) | `substrate/failure.py` | Writes no state (B3). The kernel's error types and `describe_error` stay in `kernel/errors.py`. |
```

   New:

```markdown
| `on_failure` (the failure path: a body's exception becomes one declared event, catching `Exception` only) | `substrate/producer.py` | Writes no state (B3). The error types and `describe_error` are in `substrate/exceptions.py`. |
```

9. In the same file, change lines 115–117: the home cell of each.

   Old:

```markdown
| The limits (segment, frame, blob, admission, fsync, budget, hysteresis, poll, sidecar flush, writer stats), the JSON-safe integer range, `INITIAL_TRIGGER_ID` | `substrate/kernel/constants.py` | Writes no state (B1). |
| The kind vocabulary (`VOCAB_VERSION`, `RESERVED_PREFIX`, the twelve kinds, `LIFECYCLE_KINDS`, `FAILURE_KINDS`, `InvalidReason`, `RunStatus`, `RunFailureReason`, `RunPhase`) | `substrate/kernel/kinds.py` | Writes no state (B1). |
| The naming rule (the id NewTypes, kebab case, `_wire_kind`) | `substrate/kernel/names.py` | Writes no state (B1). |
```

   New:

```markdown
| The limits (segment, frame, blob, admission, fsync, budget, hysteresis, poll, sidecar flush, writer stats), the JSON-safe integer range, `INITIAL_TRIGGER_ID` | `substrate/limits.py` | Writes no state (B1). |
| The kind vocabulary (`VOCAB_VERSION`, `RESERVED_PREFIX`, the twelve kinds, `LIFECYCLE_KINDS`, `FAILURE_KINDS`, `InvalidReason`, `RunStatus`, `RunFailureReason`, `RunPhase`) | `substrate/event.py` | Writes no state (B1). |
| The naming rule (the id NewTypes, kebab case, `_wire_kind`) | `substrate/names.py` | Writes no state (B1). |
```

10. In the same file, change lines 125–126: the first and home cells of line 125, and the home cell of line 126.

   Old:

```markdown
| Composition: `Embedded` (satisfies `kernel.protocols.EmbeddedShape`), `EmbeddedSubstrate`, `EmbeddedInput`, `embedded_substrate`, `EmbeddedRunFailed` | `substrate/composition.py` | An inner run inside a Producer, exported onto the outer Bus; writes the inner record through its Runtime (tech §20, B4). |
| The Protocols the runtime drives: `ProducerShape`, `ViewShape`, `EmbeddedShape`, `ProducerFactory`, `TriggerContext` | `substrate/kernel/protocols.py` | Write no state (B4, B15). |
```

   New:

```markdown
| Composition: `Embedded` (satisfies `producer.EmbeddedShape`), `EmbeddedSubstrate`, `EmbeddedInput`, `embedded_substrate`, `EmbeddedRunFailed` | `substrate/embedded.py`; `EmbeddedRunFailed` in `substrate/exceptions.py` | An inner run inside a Producer, exported onto the outer Bus; writes the inner record through its Runtime (tech §20, B4). |
| The Protocols the runtime drives: `ProducerShape`, `ViewShape`, `EmbeddedShape`, `ProducerFactory`, `TriggerContext` | `substrate/producer.py` (`ProducerShape`, `EmbeddedShape`, `ProducerFactory`), `substrate/view.py` (`ViewShape`), `substrate/trigger.py` (`TriggerContext`) | Write no state (B4, B15). |
```

11. In the same file, change line 133, the `ExternalEvent` row: its home cell only.

   Old:

```markdown
| `ExternalEvent`, `append_at_rest`, `RecordNotAtRestError` | `substrate/kernel/external_event.py` | What an event from outside the topology must be (`ExternalEvent`: not a reserved kind, canonical; built by `resume`, `inject_event` and `append_at_rest`), and how it is appended to a record at rest under its lock: after a pause the event and the pause restated, after a `RunFinalised` the next run's `RunStarted`, the event and a pause; writes those frames (B11, B10, B9). |
```

   New:

```markdown
| `ExternalEvent`, `append_at_rest`, `RecordNotAtRestError` | `substrate/runtime/external_event.py`; `RecordNotAtRestError` in `substrate/runtime/exceptions.py` | What an event from outside the topology must be (`ExternalEvent`: not a reserved kind, canonical; built by `resume`, `inject_event` and `append_at_rest`), and how it is appended to a record at rest under its lock: after a pause the event and the pause restated, after a `RunFinalised` the next run's `RunStarted`, the event and a pause; writes those frames (B11, B10, B9). |
```

12. In the same file, change line 233, the verified surface of the rfc8785 bridge mapping: the one path in it.

   Old:

```markdown
- **Verified surface:** `rfc8785.dumps(obj) -> bytes` (UTF-8, minimal, sorted keys); `rfc8785.dump(obj, io)` writes to a binary file-like. Accepts dict/list/str/int/float/bool/None (tuples→lists). Raises **`rfc8785.CanonicalizationError`** (or subclass) on failure. **Does NOT coerce non-`str` dict keys** — our type whitelist already mandates str keys, and `substrate/kernel/encoding.py` enforces the whitelist (int range, finite floats, str keys) BEFORE calling `dumps`, rather than relying on rfc8785 to reject. Pipeline: `obj → msgspec.to_builtins → whitelist check → rfc8785.dumps → bytes`. CI runs the RFC 8785 conformance vectors every commit (an upgrade that changes any byte fails CI). *Status: VERIFIED.*
```

   New:

```markdown
- **Verified surface:** `rfc8785.dumps(obj) -> bytes` (UTF-8, minimal, sorted keys); `rfc8785.dump(obj, io)` writes to a binary file-like. Accepts dict/list/str/int/float/bool/None (tuples→lists). Raises **`rfc8785.CanonicalizationError`** (or subclass) on failure. **Does NOT coerce non-`str` dict keys** — our type whitelist already mandates str keys, and `substrate/encoding.py` enforces the whitelist (int range, finite floats, str keys) BEFORE calling `dumps`, rather than relying on rfc8785 to reject. Pipeline: `obj → msgspec.to_builtins → whitelist check → rfc8785.dumps → bytes`. CI runs the RFC 8785 conformance vectors every commit (an upgrade that changes any byte fails CI). *Status: VERIFIED.*
```

### Content assertions

- `sh -c "! grep -n '_support' docs/api.md"` returns 0.
- `grep -c 'Defined in `substrate.names`.$' docs/api.md` prints `1`.
- `test "$(wc -l < docs/api.md)" -eq 780 && test "$(wc -l < process/WORKING_AGREEMENT.md)" -eq 413` returns 0.
- `sh -c "! grep -nE 'substrate/kernel/(trigger|encoding|constants|kinds|names|protocols|registration|external_event)\.py|substrate/views\.py|substrate/failure\.py|substrate/composition\.py|kernel/kinds\.VOCAB_VERSION|kernel/errors\.py|kernel\.protocols' process/WORKING_AGREEMENT.md"` returns 0.
- `sh -c 'for p in substrate/trigger.py substrate/view.py substrate/encoding.py substrate/producer.py substrate/limits.py substrate/event.py substrate/names.py substrate/embedded.py substrate/exceptions.py substrate/topology/exceptions.py substrate/runtime/exceptions.py; do grep -qF "\`$p\`" process/WORKING_AGREEMENT.md || exit 1; test -f "src/$p" || exit 1; done'` returns 0 (each new home is named and exists).
- `grep -c '`substrate/{producer,view,predicate,trigger,route,names}.py`, `substrate/topology/definition.py`' process/WORKING_AGREEMENT.md` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_public_api.py -q`

## observation contract

- No code changes, so no behavior changes. `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_public_api.py -q` reports `2 passed`: the `###` headings of `docs/api.md` still name exactly `substrate.__all__`.
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

`docs/api.md` names no `_support` module and keeps its headings, the registry names the eleven homes pass 1 gives in place of the eleven it replaces, and every command above returns 0.

## notes

- Inventory instance T5, its third document, and the deck row's "the canonical home registry rows for the homes this chunk moved". Card 130 takes the two architecture documents.
- `docs/api.md` names `substrate.trigger`, `substrate.event`, `substrate.route`, `substrate.topology.definition`, `substrate.topology.registration` and `substrate.record.*` as defining modules; none of those paths changes in pass 1 (deck, Settled 2), so those lines stay. Its only stale path is `substrate._support.names`.
- The registry has drifted far from the tree: many rows name `substrate/kernel/...`, `substrate/agents/...`, `substrate/record_views/...` or `substrate/language/...`, homes earlier refactors moved. This card corrects only the rows whose thing chunk 1 moves, as the deck's row says; the rest are recorded under "Chunk 1d corrections", 3, for the pass that owns them.
- Step 10 adds "`EmbeddedRunFailed` in `substrate/exceptions.py`" because card 012 moves that class; step 4 and step 11 do the same for `RegistrationError` (card 010) and `RecordNotAtRestError` (card 011).
- `process/WORKING_AGREEMENT.md` is a reference file: "One copy, edited in place" (its section "Documents"). The change is small, so no prior copy goes to `process/archive/`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
