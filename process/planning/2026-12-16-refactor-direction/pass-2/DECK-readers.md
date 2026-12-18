# Deck: readers

Cards 051 to 063, written against `2ffa17b3`, whose `src/` and `tests/` are those of `67ae74b2`. No card depends on a card of `events`.

## Concerns

From `FORM.md`, the two sections `CHUNKS.md` gives this group:

- §6: the prefix `"substrate."` is written in `event/kinds.py` and nowhere else.
- §7: `ANN401` finds nothing in the library. In `cli/` it comes on in pass 4.

## Searches

Run from the root of the worktree, at `2ffa17b3`.

**The prefix.** `git grep -nE '"substrate\.[A-Z*]?' -- 'src/substrate/*.py' | grep -v event/kinds.py`, the lines in this group's files:

```
src/substrate/cli/run.py:39:            short = kind.removeprefix("substrate.")
src/substrate/cli/utils.py:95:            if not verbose and str(env.get("kind", "")).startswith("substrate."):
src/substrate/cli/validate.py:42:            if not kind.startswith("substrate.") and kind not in declared:
src/substrate/cli/validate.py:48:            if not kind.startswith("substrate.") and kind not in declared:
src/substrate/record/projections/divergence.py:165:    if str(envelope.get("kind", "")).startswith("substrate."):
src/substrate/record/projections/divergence.py:190:    if not name_map or not str(kind).startswith("substrate."):
src/substrate/record/projections/summary.py:32:        if str(envelope.get("kind", "")).startswith("substrate."):
```

**`Any` in signatures.** `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 --output-format concise <the 16 files outside cli/>`, 35 findings, by line and column:

```
predicate/definition.py:27:17 c
producer/definition.py:26:40 run
producer/definition.py:31:31 input
producer/embedded.py:37:46 _t
producer/embedded.py:100:19 topology
producer/embedded.py:104:25 default_export
producer/embedded.py:139:28 input
producer/embedded.py:203:35 input
producer/failure.py:23:28 inp
record/inputs.py:16:22 obj
record/projections/divergence.py:37:29 rec_a
record/projections/divergence.py:37:41 rec_b
record/projections/divergence.py:77:12 rec_a
record/projections/divergence.py:77:24 rec_b
record/projections/divergence.py:140:27 value
record/projections/divergence.py:147:38 payload
record/projections/divergence.py:147:46 _d8_normalize_lifecycle
record/projections/divergence.py:163:54 _normalized_payload
record/projections/divergence.py:189:27 kind
record/projections/divergence.py:189:41 payload
record/projections/divergence.py:189:75 _apply_name_map
record/projections/divergence.py:195:23 value
record/projections/divergence.py:195:81 _map_names
record/projections/divergence.py:208:71 pa
record/projections/divergence.py:208:80 pb
record/projections/summary.py:26:42 terminal_output
record/record_reader.py:48:28 record
record/record_reader.py:131:28 payload
record/record_reader.py:135:35 payload
record/record_reader.py:135:61 resolve_blob_payload
route/route.py:29:27 raw
termination/policy.py:56:57 finalisation_payload
view/definition.py:22:24 value
view/standard.py:76:24 value
view/standard.py:106:24 value
```

**The forms that go elsewhere in the pass.** `git grep -nE 'from_envelope|build_envelope|append_envelope|TriggerContext|lifecycle_events|run_manifest|InvalidReason|Lifecycle\(' -- <the 19 files>` finds nothing, exit 1.

**Found by reading, not by a search.**

- `termination/policy.py:22`, `TermContext.event: Any`: a field, so `ANN401` does not see it. `completed` reads it. Card 057.
- `producer/embedded.py:103`, `exports: Mapping[type, Any]`: `Any` inside a type. `EmbeddedSubstrate` names the real one. Card 061.
- `docs/api.md:230` and `:440`, the signatures of `completed` and `terminal_output`. Card 063.

## Cards

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 051 | cli-run-reserved-prefix | finish | `cli/run.py`, `cli/utils.py` | none |
| 052 | cli-validate-reserved-prefix | finish | `cli/validate.py` | none |
| 053 | input-and-slot-take-object | finish | `record/inputs.py`, `route/route.py` | none |
| 054 | record-reader-parameter-types | finish, one finding left | `record/record_reader.py` | none |
| 055 | divergence-types-and-prefix | finish | `record/projections/divergence.py` | none |
| 056 | terminal-output-returns-object | finish | `record/projections/summary.py`, `tests/record/projections/test_summary.py` (new) | none |
| 057 | termination-context-event-type | finish | `termination/policy.py` | none |
| 058 | completed-takes-the-termination-context | finish | `predicate/definition.py` | 057 |
| 059 | producer-shapes-generic | finish | `producer/definition.py`, `topology/registration.py` (line 36) | none |
| 060 | on-failure-generic | finish | `producer/failure.py` | none |
| 061 | embedded-signature-types | finish | `producer/embedded.py` | none |
| 062 | standard-view-value-types | finish | `view/standard.py` | none |
| 063 | api-reference-types | docs | `docs/api.md` | 056, 058 |

Build order: the order of the numbers. No file is changed by two cards.

## Coverage

| File | Instances | Card |
| --- | --- | --- |
| `cli/run.py` | 39 | 051 |
| `cli/utils.py` | 95 | 051 |
| `cli/validate.py` | 42, 48 | 052 |
| `predicate/definition.py` | 27 | 058 |
| `producer/definition.py` | 26, 31 | 059 |
| `producer/embedded.py` | 37, 100, 103, 104, 139, 203 | 061 |
| `producer/failure.py` | 23 | 060 |
| `record/blobstore.py` | none | needs none |
| `record/inputs.py` | 16 | 053 |
| `record/live.py` | none | needs none |
| `record/projections/divergence.py` | 37 (2), 77 (2), 140, 147 (2), 163, 165, 189 (3), 190, 195 (2), 208 (2) | 055 |
| `record/projections/summary.py` | 26, 32 | 056 |
| `record/record_reader.py` | 48, 131, 135 (parameter) | 054 |
| `record/record_reader.py` | 135 (return type) | no card: open point 1 |
| `record/replay.py` | none | needs none |
| `record/sidecar.py` | none | needs none |
| `route/route.py` | 29 | 053 |
| `termination/policy.py` | 22, 56 | 057 |
| `view/definition.py` | 22 | no card: open point 2 |
| `view/standard.py` | 76, 106 | 062 |

The four files that need no card: `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/record/blobstore.py src/substrate/record/live.py src/substrate/record/replay.py src/substrate/record/sidecar.py` returns 0, and `grep -F '"substrate."'` on the same four finds nothing. Each was read in full. Where they name `Any`, it stands inside `dict[str, Any]` for a frame or a sidecar line as written, which §7 leaves.

## Cross-package

- `topology/registration.py:36` belongs to `context`. Card 059 changes it because a generic Protocol and its uses must change in one commit under `mypy --strict`.
- `docs/api.md` belongs to no group's source list. `context` changes the entry `Join`, lines 217 to 223; card 063 changes lines 230, 233 and 440.
- Lines of this group that name something another group changes: none imports a name that moves. `predicate/definition.py:14` imports `Ctx` from `trigger/context.py`, which stays.

## Open points, left to the supervisor

1. **`record/record_reader.py:135`, the return type of `resolve_blob_payload`.** §7 case 4 makes it `object`. `runtime/external_event.py:87` is `dict(resolve_blob_payload(opening["payload"], root))`, and `mypy` refuses `dict` of an `object`. The file is in `events`, and §2 has that line decode a `RunStarted`. Once it does, one line closes the finding: `-> Any:` to `-> object:`, and `docs/api.md:424` with it.
2. **`view/definition.py:22`, `ViewShape.value() -> Any`.** With `object`, `topology/join.py:42` fails: it passes the value to `_select`, which takes `Iterable[Mapping[str, Any]]`. The file is in `context`, and §4 has `Join.group` read a `Ctx` instead. Once it does, one line closes the finding: `def value(self) -> object: ...`. §7 case 3 would make the Protocol generic, which reaches `registration.py`, `run_start.py`, `provenance.py`, `context.py` and `performance.py`. The form leaves `ViewShape` to pass 3, so it does not decide between the two.

Both lines fit a closing card, which runs after the merge. Without them gate 4 fails on two findings.

## Settlements

- A record source is written `Path | str | Iterable[dict[str, Any]]` in place, with no alias. Ground: `Record.of`, `replay` and `view_at` write it so.
- `on_failure` has one type for the body's events and the failure event. Ground: the failure event must be in the Producer's `emits`, so it is one of the events the body yields.
- `ContextBody` is made generic, not deleted, though nothing uses it. Ground: §7 case 3, and the technical spec §16 names it.
