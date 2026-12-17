# Sprint 122 — `predicate/definition.py` and `trigger/context.py` are removed

```yaml
---
id: 122
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `93d58d4c` as sprints 001–121 leave it.

## scope

Remove `src/substrate/predicate/definition.py` and `src/substrate/trigger/context.py`, the re-exports that sprints 048 and 052 left. The property to check: both files are gone, no file under `src`, `tests`, `scripts` or `research`, and not `pyproject.toml`, names either module, and every test module still imports.

## prerequisites

- 048, 052 (both files are re-exports)
- 109–114 (the importers inside the chunk), 120 (`_support/contracts.py`, which imported `substrate.trigger.context`, is gone)
- 054–108 (the importers outside the chunk: four files import `substrate.predicate.definition` and four import `substrate.trigger.context`, among the files those cards name)
- 117 (`pyproject.toml` names `substrate.predicate` and `substrate.trigger`, not the two modules)
- 121 (`tests/kernel/test_typed_topology.py` no longer imports either module and no longer asserts the path `trigger/context.py`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/predicate/definition.py` (7 lines)
- `src/substrate/trigger/context.py` (7 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/predicate/__init__.py` and `src/substrate/trigger/__init__.py` are not touched; NOTE 10 stays where it is.
- The path `substrate.trigger`, which substrate-ui imports, does not change.
- No test is removed, skipped or changed by this card. The one test that named these two paths, `test_trigger_import_orders_and_exports`, was changed by sprint 121 for that reason.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/predicate/definition.py` (removed)
- `src/substrate/trigger/context.py` (removed)

### Steps

1. Run `sh -c "! git grep -nE 'predicate\.definition|predicate import definition|trigger\.context|trigger import context' -- src tests scripts research pyproject.toml"`. It returns 0 and prints nothing when no file names either module. If it prints a line, stop: a prerequisite card has not run.
2. `git rm src/substrate/predicate/definition.py src/substrate/trigger/context.py`.

### Content assertions

- `test ! -e src/substrate/predicate/definition.py` returns 0.
- `test ! -e src/substrate/trigger/context.py` returns 0.
- `test "$(git ls-files src/substrate/predicate)" = "src/substrate/predicate/__init__.py"` returns 0.
- `sh -c "! git grep -nE 'predicate\.definition|predicate import definition|trigger\.context|trigger import context' -- src tests scripts research pyproject.toml"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import importlib.util as u, substrate, substrate.predicate as p, substrate.trigger as t; assert u.find_spec('substrate.predicate.definition') is None and u.find_spec('substrate.trigger.context') is None; assert substrate.Predicate is p.Predicate is t.Predicate and substrate.Ctx is t.Ctx and t.TriggerContext"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/record tests/test_public_api.py tests/command_line tests/conformance/test_conformance.py -q`
- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf`

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py -q` returns 0: the import-order test, as sprint 121 leaves it, imports `substrate.predicate` and `substrate.trigger` in each order and finds the same objects.
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

The two files are gone, nothing names `substrate.predicate.definition` or `substrate.trigger.context`, every test module imports, and every command above returns 0.

## notes

- Inventory instances P1 and P3; deck, Settled 13. `predicate/` then holds only `__init__.py`; sprint 125 makes it `predicate.py`.
- Checklist C12: this card removes two paths a test named. The test was changed, not removed, by sprint 121, which comes before this card for that reason.
- `pyproject.toml` is in the search because a contract that still named either module would make `lint-imports` raise `Module '...' does not exist.`
- `--collect-only` over `tests` and `research/tests` imports every test module, so an importer the search missed fails the command.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
