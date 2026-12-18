# Sprint 130 — the two architecture documents name the module that holds each part

```yaml
---
id: 130
status: pending
phase: 1
pass_kind: docs
---
```

Kind: retarget (docs). Written against substrate `bac064fc`. No card before this one changes either file.

## scope

Change the lines of `docs/architecture/topology-and-runtime.md` and `docs/architecture/public-api-migration.md` that name a source path pass 1 removes (`producer/definition.py`, `view/definition.py`, `view/standard.py`, `trigger/context.py`, `trigger/definition.py`, `predicate/definition.py`, the folders `producer/`, `view/` and `_support/`) so each names the module that holds the thing when pass 1 ends: `producer.py`, `view.py`, `trigger.py`, `predicate.py`, `embedded.py`, and the root modules `exceptions.py`, `limits.py`, `names.py` and `encoding.py`. The property to check: neither document names `_support`, an old module under `producer/`, `view/`, `trigger/` or `predicate/`, or the folder `producer/` or `view/` as a path, and each part in the first document's table points at a file that exists.

## prerequisites

- 049 (`embedded.py`), 125, 126, 127, 128 (`predicate.py`, `producer.py`, `view.py`, `trigger.py`), 129 (`_support/` is gone)
- Deck order: this card runs after 129.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `docs/architecture/topology-and-runtime.md` (124 lines)
- `docs/architecture/public-api-migration.md` (81 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the lines below change. `topology-and-runtime.md` keeps its 124 lines; `public-api-migration.md` gains one table row and is then 82 lines.
- The rows for Event, Bus, Route, Termination, Topology, Builder, Runtime and Record in the first document's table, its sections "A graph executes one append at a time", "Two ways to author one topology" (with its code block) and "What surrounds the core", and every other line of the second document, are not touched. `termination/` and `topology/` stay packages through pass 1 (deck, Settled 2), so their paths stay.
- No source or test file changes. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `docs/architecture/topology-and-runtime.md`
- `docs/architecture/public-api-migration.md`

### Steps

1. In `docs/architecture/topology-and-runtime.md`, change line 13.

   Old:

```markdown
| Producer | Typed input and output declaration around a computation | `producer/definition.py` |
```

   New:

```markdown
| Producer | Typed input and output declaration around a computation | `producer.py` |
```

2. In the same file, change lines 15–18.

   Old:

```markdown
| View | A projection of preceding events | `view/definition.py`; standard projections in `view/standard.py` |
| Context | The event and declared inputs a trigger can inspect | `trigger/context.py` |
| Predicate | The typed condition a trigger evaluates | `predicate/definition.py` |
| Trigger | Event subscription, condition, input construction and firing policy | `trigger/definition.py` |
```

   New:

```markdown
| View | A projection of preceding events | `view.py`, with the standard projections |
| Context | The event and declared inputs a trigger can inspect | `trigger.py` |
| Predicate | The typed condition a trigger evaluates | `predicate.py` |
| Trigger | Event subscription, condition, input construction and firing policy | `trigger.py` |
```

3. In the same file, change lines 28–31, the end of the paragraph that begins at line 26. Lines 26–27 stay.

   Old:

```markdown
composition of those pieces. Small helper modules live under the concept they implement:
producer embedding and failure handling under `producer/`, joins under `topology/`, standard
views under `view/`, and record projections under `record/projections/`. `_support/` is private
implementation support, not a consumer API.
```

   New:

```markdown
composition of those pieces. Helpers live with the concept they serve: failure handling in
`producer.py`, standard views in `view.py`, joins under `topology/`, and record projections
under `record/projections/`. A topology run inside a producer is `embedded.py`. Exceptions,
limits, names and canonical encoding are the root modules of those names.
```

4. In `docs/architecture/public-api-migration.md`, change line 19, the third line of the paragraph at lines 16–21. Lines 16–18, 20 and 21 stay.

   Old:

```markdown
Do not import `_support` or infer a callable from a same-named child module. For example,
```

   New:

```markdown
Do not infer a callable from a same-named child module. For example,
```

5. In the same file, replace lines 27–30, four rows of the table, with five rows.

   Old:

```markdown
| Typed context inside the trigger module | `trigger/context.py` |
| Typed predicate alias inside the trigger module | `predicate/definition.py` |
| Producer definition, embedding and failure helpers | `producer/` |
| View definition and root view helpers | `view/` |
```

   New:

```markdown
| Typed context inside the trigger module | `trigger.py` |
| Typed predicate alias inside the trigger module | `predicate.py` |
| Producer definition and failure helper | `producer.py` |
| Producer embedding | `embedded.py` |
| View definition and root view helpers | `view.py` |
```

### Content assertions

- ``sh -c "! grep -nE '_support|(producer|view|trigger|predicate)/(definition|standard|context|embedded|failure)|\`(producer|view|trigger|predicate)/\`' docs/architecture/topology-and-runtime.md docs/architecture/public-api-migration.md"`` returns 0. The pattern names the old module paths and the old folders as backticked paths only. Before the card it prints the twelve lines steps 1–5 change (`topology-and-runtime.md` 13, 15–18, 29, 30; `public-api-migration.md` 19, 27–30) and no other; it does not match the prose that stays (`topology-and-runtime.md:78` "producer/view objects", `public-api-migration.md:37` "code-review/", `:77` "producer/trigger identities").
- `grep -c '| `producer.py` |$' docs/architecture/topology-and-runtime.md` prints `1`.
- `grep -c '`trigger.py` |$' docs/architecture/topology-and-runtime.md` prints `2`.
- `grep -c '| Producer embedding | `embedded.py` |$' docs/architecture/public-api-migration.md` prints `1`.
- `test "$(wc -l < docs/architecture/topology-and-runtime.md)" -eq 124 && test "$(wc -l < docs/architecture/public-api-migration.md)" -eq 82` returns 0.
- `sh -c 'for f in producer.py view.py trigger.py predicate.py embedded.py exceptions.py limits.py names.py encoding.py event.py bus.py route.py termination/policy.py termination/recipes.py topology/definition.py topology/registration.py topology/join.py topology/builder.py runtime/execution.py; do test -f "src/substrate/$f" || exit 1; done'` returns 0 (every source file the first document names exists).

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_public_api.py -q`

The card changes two Markdown documents and no Python file, so it runs no `ruff` or `mypy` command (direction 25).

## observation contract

- No code changes, so no behavior changes. `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_public_api.py -q` reports `2 passed`, as before the card; it reads `docs/api.md`, not these documents, and is run to show the docs tree is consistent with the package root.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The two architecture documents name `producer.py`, `view.py`, `trigger.py`, `predicate.py` and `embedded.py` where they named the part packages and `_support/`, every path in the first document's table exists, and every command above returns 0.

## notes

- Inventory instance T5, two of its three documents (search S13 printed them for `_support`, `producer.failure` or `trigger/context`). Card 131 takes the third, `docs/api.md`.
- The new sentence of step 3 replaces "`_support/` is private implementation support, not a consumer API" because `_support/` does not exist after card 129; its pieces are the root modules card 129's deck rows list (deck, "What the chunk looks like when pass 1 ends"). The sentence says where each now lives and nothing about how it got there (deck, Settled 9).
- The second document's table is a record of former and current owners; its rows keep the former-owner wording and change only the current owner, except that "embedding" gets a row of its own because it no longer sits with the Producer (deck, Settled 10).
- No code block in either document imports a path that moves: the first imports from `substrate` only, the second from `substrate` only.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
