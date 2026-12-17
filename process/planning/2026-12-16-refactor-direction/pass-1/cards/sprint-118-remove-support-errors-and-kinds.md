# Sprint 118 — `_support/errors.py` and `_support/kinds.py` are removed

```yaml
---
id: 118
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `93d58d4c` as sprints 001–117 leave it.

## scope

Remove `src/substrate/_support/errors.py` and `src/substrate/_support/kinds.py`, the re-exports of `substrate.exceptions` and of the kind vocabulary in `substrate.event` that sprints 001 and 002 left. The property to check: both files are gone, no file under `src`, `tests`, `scripts` or `research` names either module, and every test module still imports.

## prerequisites

- 001, 002 (both files are re-exports)
- 005, 010, 012, 017–019, 021–029 (the importers inside the chunk)
- 054–108 (the importers outside the chunk; the inventory lists 34 files that import `_support.errors` and 29 that import `_support.kinds`, among the files those cards name)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/_support/errors.py` (41 lines)
- `src/substrate/_support/kinds.py` (54 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/exceptions.py` and `src/substrate/event.py` are not touched.
- `src/substrate/_support/__init__.py` and the other four `_support` modules stay; `pyproject.toml` is not changed (`substrate._support` still exists).
- No test is removed, skipped or changed.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/_support/errors.py` (removed)
- `src/substrate/_support/kinds.py` (removed)

### Steps

1. Run `sh -c "! git grep -nE '_support\.(errors|kinds)|(^|[^a-z])_support import' -- src tests scripts research"`. It returns 0 and prints nothing when no file names either module. If it prints a line, stop: a prerequisite card has not run.
2. `git rm src/substrate/_support/errors.py src/substrate/_support/kinds.py`.

### Content assertions

- `test ! -e src/substrate/_support/errors.py` returns 0.
- `test ! -e src/substrate/_support/kinds.py` returns 0.
- `sh -c "! git grep -nE '_support\.(errors|kinds)|(^|[^a-z])_support import' -- src tests scripts research"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import importlib.util as u, substrate, substrate.exceptions as x, substrate.event as e; assert u.find_spec('substrate._support.errors') is None and u.find_spec('substrate._support.kinds') is None; assert substrate.SubstrateError is x.SubstrateError and substrate.RUN_STARTED is e.RUN_STARTED and e.VOCAB_VERSION == '0.8'"` returns 0.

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

The two files are gone, nothing names `substrate._support.errors` or `substrate._support.kinds`, every test module imports, and every command above returns 0.

## notes

- Inventory instances N2 and N3; deck, Settled 13. The files' history stays in git; `git log --follow src/substrate/exceptions.py` reaches the old `errors.py` through the move of sprint 001.
- The search pattern is written so that it does not match `substrate.testing_support`: that package has no module named `errors` or `kinds`, and the second alternative, `(^|[^a-z])_support import`, refuses a letter before `_support`, which leaves out the two lines that read `from substrate.testing_support import runtime_faults` (`tests/kernel/test_cancel_before_start.py:22`, `tests/kernel/test_hold_resumed_run_start.py:12`).
- `--collect-only` over `tests` and `research/tests` imports every test module, so an importer the search missed fails the command.
- substrate-ui imports neither module (inventory, concern 8: six chunk-1 paths, none under `_support`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
