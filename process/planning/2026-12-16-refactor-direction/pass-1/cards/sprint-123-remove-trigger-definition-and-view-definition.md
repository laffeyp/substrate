# Sprint 123 — `trigger/definition.py` and `view/definition.py` are removed

```yaml
---
id: 123
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `93d58d4c` as sprints 001–122 leave it.

## scope

Remove `src/substrate/trigger/definition.py` and `src/substrate/view/definition.py`, the re-exports that sprints 053 and 046 left. The property to check: both files are gone, no file under `src`, `tests`, `scripts` or `research`, and not `pyproject.toml`, names either module, and every test module still imports.

## prerequisites

- 046, 053 (both files are re-exports)
- 109–114 (the importers inside the chunk), 120 (`_support/contracts.py`, which imported `substrate.view.definition`, is gone)
- 054–108 (the importers outside the chunk: 18 files import `substrate.view.definition`, among the files those cards name; none imports `substrate.trigger.definition`)
- 117 (`pyproject.toml` names `substrate.trigger` and `substrate.view`, not the two modules)
- 121 (`tests/kernel/test_typed_topology.py` no longer imports `substrate.trigger.definition` and no longer asserts the path `trigger/definition.py`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/trigger/definition.py` (28 lines)
- `src/substrate/view/definition.py` (7 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/trigger/__init__.py` and `src/substrate/view/__init__.py` are not touched; NOTE 9 stays where it is.
- `src/substrate/topology/definition.py` is a different file and stays: substrate-ui imports `substrate.topology.definition`.
- No test is removed, skipped or changed by this card. The one test that named `trigger/definition.py` was changed by sprint 121 for that reason.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/trigger/definition.py` (removed)
- `src/substrate/view/definition.py` (removed)

### Steps

1. Run `sh -c "! git grep -nE 'trigger\.definition|trigger import definition|view\.definition|view import definition' -- src tests scripts research pyproject.toml"`. It returns 0 and prints nothing when no file names either module. If it prints a line, stop: a prerequisite card has not run.
2. `git rm src/substrate/trigger/definition.py src/substrate/view/definition.py`.

### Content assertions

- `test ! -e src/substrate/trigger/definition.py` returns 0.
- `test ! -e src/substrate/view/definition.py` returns 0.
- `test -f src/substrate/topology/definition.py` returns 0.
- `test "$(git ls-files src/substrate/trigger)" = "src/substrate/trigger/__init__.py"` returns 0.
- `sh -c "! git grep -nE 'trigger\.definition|trigger import definition|view\.definition|view import definition' -- src tests scripts research pyproject.toml"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import importlib.util as u, substrate, substrate.trigger as t, substrate.view as v; assert u.find_spec('substrate.trigger.definition') is None and u.find_spec('substrate.view.definition') is None; assert substrate.Trigger is t.Trigger and substrate.View is v.View and v.ViewShape"` returns 0.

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

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py -q` returns 0, with the import-order test as sprint 121 leaves it.
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

The two files are gone, nothing names `substrate.trigger.definition` or `substrate.view.definition`, every test module imports, and every command above returns 0.

## notes

- Inventory instances P3 and P2; deck, Settled 13. `trigger/` then holds only `__init__.py` (sprint 128 makes it `trigger.py`); `view/` holds `__init__.py` and the re-export `standard.py`, which sprint 124 removes.
- The search pattern names `trigger.definition` and `view.definition`; it does not match `topology.definition`, which stays.
- Checklist C12: the test that named `trigger/definition.py` was changed, not removed, by sprint 121.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
