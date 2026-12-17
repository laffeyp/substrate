# Sprint 124 — `view/standard.py` and `producer/definition.py` are removed

```yaml
---
id: 124
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `93d58d4c` as sprints 001–123 leave it.

## scope

Remove `src/substrate/view/standard.py` and `src/substrate/producer/definition.py`, the re-exports that sprints 047 and 051 left. The property to check: both files are gone, no file under `src`, `tests`, `scripts` or `research`, and not `pyproject.toml`, names either module, and every test module still imports.

## prerequisites

- 047, 051 (both files are re-exports)
- 109–114 (the importers inside the chunk), 115 (`producer/failure.py`, which imported `.definition`, is gone), 120 (`_support/contracts.py`, which imported `substrate.producer.definition`, is gone)
- 054–108 (the importers outside the chunk: 22 files import `substrate.view.standard`; `substrate.producer.definition` is imported by the files search S8 of the inventory lists, by `tests/kernel/test_declaration_state_shared.py:22` in the form `from substrate.producer import definition`, and named inside two strings at `tests/command_line/test_command_line.py:199,300`)
- 117 (`pyproject.toml` names `substrate.view` and `substrate.producer`, not the two modules)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/view/standard.py` (21 lines)
- `src/substrate/producer/definition.py` (24 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/view/__init__.py` and `src/substrate/producer/__init__.py` are not touched; NOTE 9 and NOTE 14 stay where they are.
- No test is removed, skipped or changed.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/standard.py` (removed)
- `src/substrate/producer/definition.py` (removed)

### Steps

1. Run `sh -c "! git grep -nE 'view\.standard|view import standard|producer\.definition|producer import definition' -- src tests scripts research pyproject.toml"`. It returns 0 and prints nothing when no file names either module. If it prints a line, stop: a prerequisite card has not run.
2. `git rm src/substrate/view/standard.py src/substrate/producer/definition.py`.

### Content assertions

- `test ! -e src/substrate/view/standard.py` returns 0.
- `test ! -e src/substrate/producer/definition.py` returns 0.
- `test "$(git ls-files src/substrate/view)" = "src/substrate/view/__init__.py"` returns 0.
- `test "$(git ls-files src/substrate/producer)" = "src/substrate/producer/__init__.py"` returns 0.
- `sh -c "! git grep -nE 'view\.standard|view import standard|producer\.definition|producer import definition' -- src tests scripts research pyproject.toml"` returns 0.
- `sh -c "! git grep -nE '(predicate|producer|view|trigger)\.(definition|standard|context|embedded|failure)' -- src tests scripts research pyproject.toml"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import importlib.util as u, substrate, substrate.view as v, substrate.producer as p; assert u.find_spec('substrate.view.standard') is None and u.find_spec('substrate.producer.definition') is None; assert substrate.KindCount is v.KindCount and substrate.Producer is p.Producer and substrate.on_failure is p.on_failure"` returns 0.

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

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

The two files are gone, each of the four part folders holds only its `__init__.py`, nothing names an inner module of the four packages, and every command above returns 0.

## notes

- Inventory instances P2 and P5; deck, Settled 13. After this card `predicate/`, `producer/`, `view/` and `trigger/` each hold one file; sprints 125–128 make each a module.
- The sixth content assertion sweeps for every inner-module name the four packages ever had, the two this card removes and the six that sprints 115, 116, 122 and 123 removed.
- `tests/command_line/test_command_line.py` runs the command line on topology files it writes from strings; two of those strings held `from substrate.producer.definition import Producer` until the card for that file changed them. The search in step 1 reads strings as well as import statements, and `tests/command_line` is in the command list.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
