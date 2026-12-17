# Sprint 120 — `_support/encoding.py` and `_support/contracts.py` are removed

```yaml
---
id: 120
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `93d58d4c` as sprints 001–119 leave it.

## scope

Remove `src/substrate/_support/encoding.py` and `src/substrate/_support/contracts.py`, the re-exports of `substrate.encoding` and of the Producer, View and Trigger shapes that sprints 005 and 009 left. The property to check: both files are gone, no file under `src`, `tests`, `scripts` or `research` names either module, and `src/substrate/_support/` holds only `__init__.py`.

## prerequisites

- 005, 009 (both files are re-exports)
- 020, 021, 023–025, 027, 028 (the importers inside the chunk)
- 054–108 (the importers outside the chunk, among the files those cards name)
- 118, 119 (the other four `_support` modules are gone)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/_support/encoding.py` (25 lines)
- `src/substrate/_support/contracts.py` (10 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/encoding.py` and the package files that define the shapes are not touched.
- `src/substrate/_support/__init__.py` stays, and `pyproject.toml` is not changed: `substrate._support` is still named in four contract lists, and the package must exist until sprint 129 removes both.
- No test is removed, skipped or changed.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/_support/encoding.py` (removed)
- `src/substrate/_support/contracts.py` (removed)

### Steps

1. Run `sh -c "! git grep -nE '_support\.(encoding|contracts)|(^|[^a-z])_support import' -- src tests scripts research"`. It returns 0 and prints nothing when no file names either module. If it prints a line, stop: a prerequisite card has not run.
2. `git rm src/substrate/_support/encoding.py src/substrate/_support/contracts.py`.

### Content assertions

- `test ! -e src/substrate/_support/encoding.py` returns 0.
- `test ! -e src/substrate/_support/contracts.py` returns 0.
- `test "$(git ls-files src/substrate/_support)" = "src/substrate/_support/__init__.py"` returns 0.
- `sh -c "! git grep -nE '_support\.(errors|kinds|limits|names|encoding|contracts)|(^|[^a-z])_support import' -- src tests scripts research"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import importlib.util as u, substrate.encoding as e, substrate.producer as p, substrate.view as v, substrate.trigger as t; assert u.find_spec('substrate._support.encoding') is None and u.find_spec('substrate._support.contracts') is None; assert e.content_hash(None).startswith('sha256:') and p.ProducerShape and v.ViewShape and t.TriggerContext"` returns 0.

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

The two files are gone, `_support/` holds only its `__init__.py`, nothing names a `_support` module, and every command above returns 0.

## notes

- Inventory instances N6 and N7; deck, Settled 13.
- `_support/contracts.py` was the last file of the chunk that imported `substrate.producer.definition`, `substrate.trigger.context` and `substrate.view.definition`; with it gone, sprints 122–124 can remove those modules once the importers outside the chunk have moved.
- `src/substrate/_support/__init__.py` is two licence lines (inventory, E2); it goes in sprint 129, with the four `substrate._support` entries of `pyproject.toml`.
- The second alternative of the search pattern refuses a letter before `_support`, so it does not match `from substrate.testing_support import ...`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
