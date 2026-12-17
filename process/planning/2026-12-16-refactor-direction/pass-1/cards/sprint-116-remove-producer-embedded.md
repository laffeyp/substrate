# Sprint 116 — `producer/embedded.py` is removed

```yaml
---
id: 116
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `93d58d4c` as sprints 001–115 leave it.

## scope

Remove `src/substrate/producer/embedded.py`, the re-export of `substrate.embedded` that sprint 049 left, and take `substrate.producer.embedded` out of the four places `pyproject.toml` names it. The property to check: the file is gone, no file under `src`, `tests`, `scripts` or `research` names the module, and `lint-imports` reports 8 contracts kept.

## prerequisites

- 049 (the file is a re-export), 050 (`substrate.embedded` is in the contracts), 114 (`src/substrate/__init__.py` imports from `substrate.embedded`)
- 065 (`src/substrate/conformance/run_checks.py`), 071 (`src/substrate/examples/spec_references/codesynth.py`), 091 (`tests/kernel/test_to_registration.py`) and 092 (`tests/library/test_composition.py`), the four importers outside the chunk
- 115 (the `pyproject.toml` lines quoted below are as that card leaves them)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/producer/embedded.py` (25 lines)
- `pyproject.toml`, the section `[tool.importlinter]`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/embedded.py`, with NOTE 13, is not touched.
- `substrate.embedded` stays in all four places `pyproject.toml` names it.
- No contract is removed or renamed; `ignore_imports` stays empty.
- No test is removed, skipped or changed.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/embedded.py` (removed)
- `pyproject.toml`

### Steps

1. Run `sh -c "! git grep -nE 'producer\.embedded|producer import embedded' -- src tests scripts research"`. It returns 0 and prints nothing when no file names the module. If it prints a line, stop: a prerequisite card has not run.
2. `git rm src/substrate/producer/embedded.py`.
3. In `pyproject.toml`, the fourth entry of `layers` of the contract "building blocks: preserve the mapped dependency layers" loses its first member.

   Old start of the string:

```
  "substrate.producer.embedded | substrate.topology.join | substrate.termination.recipes |
```

   New start of the string:

```
  "substrate.topology.join | substrate.termination.recipes |
```

4. In `forbidden_modules` of the contract "core implementations remain closed to helpers and higher layers", delete one line.

   Old:

```toml
forbidden_modules = [
  "substrate.producer.embedded",
  "substrate.embedded",
```

   New:

```toml
forbidden_modules = [
  "substrate.embedded",
```

5. In the `source_modules` line of the contract "general computation imports no adapters, concrete topologies, examples or research", and again in the `source_modules` line of the contract "production code imports no test support", make the same replacement once.

   Old:

```
"substrate.producer.embedded", "substrate.embedded",
```

   New:

```
"substrate.embedded",
```

### Content assertions

- `test ! -e src/substrate/producer/embedded.py` returns 0.
- `sh -c "! grep -q 'producer\.embedded' pyproject.toml"` returns 0.
- `grep -c 'substrate\.embedded' pyproject.toml` prints `4`.
- `sh -c "! git grep -nE 'producer\.embedded|producer import embedded' -- src tests scripts research"` returns 0.
- `test "$(git ls-files src/substrate/producer | sort | tr '\n' ' ')" = "src/substrate/producer/__init__.py src/substrate/producer/definition.py "` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import importlib.util as u, substrate, substrate.embedded as e; assert u.find_spec('substrate.producer.embedded') is None; assert substrate.Embedded is e.Embedded"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import tomllib; c = tomllib.load(open('pyproject.toml', 'rb'))['tool']['importlinter']['contracts']; L = c[0]['layers']; assert len(c) == 8 and len(L) == 6 and L[3].startswith('substrate.topology.join |') and L[4] == 'substrate.embedded'"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/library/test_composition.py tests/kernel/test_to_registration.py tests/test_public_api.py tests/test_installed_public_examples.py -q`
- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf`

## observation contract

- `uv run --locked --extra dev --python 3.12 lint-imports` ends with the line `Contracts: 8 kept, 0 broken.`
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

`producer/embedded.py` is gone, nothing names `substrate.producer.embedded`, the eight contracts are kept, and every command above returns 0.

## notes

- Inventory instances P5 and T4; deck, Settled 10 and 13. The folder `producer/` then holds `__init__.py` and the re-export `definition.py`.
- Sprint 117 follows this card and not the other way round: while `producer/embedded.py` exists it is a module inside `substrate.producer` that imports `substrate.embedded`, one layer up, so `substrate.producer` cannot yet be named as a member of the bottom layer.
- The name leaves the two `source_modules` lines as well, for the reason sprint 115 gives: import-linter raises on a source module that does not exist.
- Conformance check 7 runs an embedded run; `src/substrate/conformance/run_checks.py` imports it from `substrate.embedded` since sprint 065.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
