# Sprint 153 — `docs/api.md` and the registry name where the part-specific names now live

```yaml
---
id: 153
status: pending
phase: 1
pass_kind: docs
---
```

Kind: retarget (docs). Written against substrate `76feb96b` as card 131 leaves `docs/api.md` and `process/WORKING_AGREEMENT.md`.

## scope

Change the module `docs/api.md` names for `ViewName`, from `substrate.names` to `substrate.view`, and the registry row of `process/WORKING_AGREEMENT.md` for the naming rule, so its first cell names what `substrate/names.py` holds after cards 139–141 and 152 and its Notes cell names the part module of each name that left it. The property to check: `docs/api.md` says `ViewName` is defined in `substrate.view` and keeps every `###` heading, `tests/test_public_api.py` passes, and the registry row names `substrate/trigger.py`, `substrate/producer.py`, `substrate/route.py` and `substrate/view.py` for `TriggerId` and `always`, `ProducerKind`, `RouteId` and `ViewName`.

## prerequisites

- 131 (both files are as that card leaves them: line 688 of `docs/api.md` says `Defined in \`substrate.names\`.`, line 117 of `process/WORKING_AGREEMENT.md` names `substrate/names.py`)
- 139, 140, 141, 152 (the five names are in their part modules)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `docs/api.md` (780 lines)
- `process/WORKING_AGREEMENT.md` (413 lines)
- `tests/test_public_api.py` (read only, not changed: it reads the `###` headings of `docs/api.md`)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the two lines below change, each line for one line. `docs/api.md` keeps its 780 lines and every `###` heading; `process/WORKING_AGREEMENT.md` keeps its 413 lines. No registry row is added or removed.
- Row 61 of the registry (the typed declaration, home `substrate/{producer,view,predicate,trigger,route,names}.py`, `substrate/topology/definition.py` after card 131) stays: the identifier NewTypes are in those modules.
- `process/BLACKBOARD.md` is not touched.
- No source or test file changes. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `docs/api.md`
- `process/WORKING_AGREEMENT.md`

### Steps

1. In `docs/api.md`, change line 688, under `### \`ViewName\``.

   Old:

```markdown
A `NewType` over `str` for the derived name of a View (`kind-buffer-candidate`). Defined in `substrate.names`.
```

   New:

```markdown
A `NewType` over `str` for the derived name of a View (`kind-buffer-candidate`). Defined in `substrate.view`.
```

2. In `process/WORKING_AGREEMENT.md`, change line 117, the naming-rule row: its first cell and its Notes cell. The home cell stays.

   Old:

```markdown
| The naming rule (the id NewTypes, kebab case, `_wire_kind`) | `substrate/names.py` | Writes no state (B1). |
```

   New:

```markdown
| The naming rule (`InstanceId`, `ContentHash`, `CanonicalValue`, kebab case, `_wire_kind`) | `substrate/names.py` | Writes no state (B1). The names of one part live in that part's module: `TriggerId` and `always` in `substrate/trigger.py`, `ProducerKind` in `substrate/producer.py`, `RouteId` in `substrate/route.py`, `ViewName` in `substrate/view.py`. |
```

### Content assertions

- `grep -c 'Defined in `substrate.view`.$' docs/api.md` prints `1`.
- `sh -c "! grep -q 'Defined in \`substrate.names\`' docs/api.md"` returns 0.
- `test "$(wc -l < docs/api.md)" -eq 780 && test "$(wc -l < process/WORKING_AGREEMENT.md)" -eq 413` returns 0.
- `grep -c '^| The naming rule (`InstanceId`, `ContentHash`, `CanonicalValue`, kebab case, `_wire_kind`) | `substrate/names.py` |' process/WORKING_AGREEMENT.md` prints `1`.
- `grep -c '`TriggerId` and `always` in `substrate/trigger.py`, `ProducerKind` in `substrate/producer.py`, `RouteId` in `substrate/route.py`, `ViewName` in `substrate/view.py`. |$' process/WORKING_AGREEMENT.md` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.names as n, substrate.trigger as t, substrate.producer as p, substrate.route as r, substrate.view as v; assert all(hasattr(n, k) for k in ('InstanceId', 'ContentHash', 'CanonicalValue', 'kebab', '_wire_kind')); assert not any(hasattr(n, k) for k in ('TriggerId', 'always', 'ProducerKind', 'RouteId', 'ViewName')); assert t.TriggerId and t.always and p.ProducerKind and r.RouteId and v.ViewName"` returns 0 (the row says what the code holds).

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_public_api.py -q`

The card changes two Markdown documents and no Python file, so it runs no `ruff` or `mypy` command (direction 25).

## observation contract

- No code changes, so no behavior changes. `tests/test_public_api.py` reports `2 passed`: the `###` headings of `docs/api.md` still name exactly `substrate.__all__`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`docs/api.md` names `substrate.view` as the home of `ViewName`, the naming-rule row names what `names.py` holds and where the four part-specific names went, and every command above returns 0.

## notes

- Gap C of the review, its documents. The deck row planned "a row or rows for the NewTypes now in `trigger.py`, `producer.py`, `route.py` and `view.py`"; the card puts them in the Notes cell of the existing row instead of adding rows. The registry's rows for those four modules (69, 70, 126 and the typed-declaration row 61) describe whole parts, and a row per NewType would give one module several rows for one concern; one row, one line, keeps the file's line count and card 131's one-line-for-one-line form. Recorded in the deck, "Cards 142–153".
- `docs/api.md` names no module for `TriggerId`, `ProducerKind`, `RouteId` or `always`: none is in `substrate.__all__`, and line 87 writes `when=always` as the signature shows it. So line 688 is the document's only change.
- `process/WORKING_AGREEMENT.md` is a reference file, "One copy, edited in place" (its section "Documents"); the change is one line, so no prior copy goes to `process/archive/`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
