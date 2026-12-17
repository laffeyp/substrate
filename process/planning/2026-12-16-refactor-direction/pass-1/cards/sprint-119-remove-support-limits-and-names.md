# Sprint 119 — `_support/limits.py` and `_support/names.py` are removed

```yaml
---
id: 119
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `93d58d4c` as sprints 001–118 leave it.

## scope

Remove `src/substrate/_support/limits.py` and `src/substrate/_support/names.py`, the re-exports of `substrate.limits` and `substrate.names` that sprints 003 and 004 left. The property to check: both files are gone, no file under `src`, `tests`, `scripts` or `research` names either module, and every test module still imports.

## prerequisites

- 003, 004 (both files are re-exports)
- 005, 016, 018–021, 023, 025, 027, 029 (the importers inside the chunk)
- 054–108 (the importers outside the chunk, among the files those cards name)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/_support/limits.py` (35 lines)
- `src/substrate/_support/names.py` (29 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/limits.py` and `src/substrate/names.py` are not touched.
- `src/substrate/_support/__init__.py`, `_support/encoding.py` and `_support/contracts.py` stay; `pyproject.toml` is not changed.
- No test is removed, skipped or changed.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/_support/limits.py` (removed)
- `src/substrate/_support/names.py` (removed)

### Steps

1. Run `sh -c "! git grep -nE '_support\.(limits|names)|(^|[^a-z])_support import' -- src tests scripts research"`. It returns 0 and prints nothing when no file names either module. If it prints a line, stop: a prerequisite card has not run.
2. `git rm src/substrate/_support/limits.py src/substrate/_support/names.py`.

### Content assertions

- `test ! -e src/substrate/_support/limits.py` returns 0.
- `test ! -e src/substrate/_support/names.py` returns 0.
- `sh -c "! git grep -nE '_support\.(limits|names)|(^|[^a-z])_support import' -- src tests scripts research"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import importlib.util as u, substrate, substrate.limits as l, substrate.names as n; assert u.find_spec('substrate._support.limits') is None and u.find_spec('substrate._support.names') is None; assert substrate.BLOB_THRESHOLD_BYTES is l.BLOB_THRESHOLD_BYTES and substrate.ViewName is n.ViewName and n.kebab('KindCount') == 'kind-count'"` returns 0.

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

The two files are gone, nothing names `substrate._support.limits` or `substrate._support.names`, every test module imports, and every command above returns 0.

## notes

- Inventory instances N4 and N5; deck, Settled 13.
- The second alternative of the search pattern refuses a letter before `_support`, so it does not match `from substrate.testing_support import ...`; `substrate.testing_support` has no module named `limits` or `names`.
- `--collect-only` over `tests` and `research/tests` imports every test module, so an importer the search missed fails the command.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
