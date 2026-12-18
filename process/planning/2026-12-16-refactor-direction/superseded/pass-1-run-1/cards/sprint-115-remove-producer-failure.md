# Sprint 115 — `producer/failure.py` is removed

```yaml
---
id: 115
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `93d58d4c` as sprints 001–053 and 054–114 leave it.

## scope

Remove `src/substrate/producer/failure.py`, the re-export of `on_failure` that sprint 013 left, and take `substrate.producer.failure` out of the four places `pyproject.toml` names it. The property to check: the file is gone, no file under `src`, `tests`, `scripts` or `research` names the module, and `lint-imports` reports 8 contracts kept.

## prerequisites

- 013 (the file is a re-export), 029 (`src/substrate/__init__.py` imports `on_failure` from `substrate.producer`)
- 067 (`src/substrate/topologies/coding_flow/__init__.py`) and 085 (`tests/kernel/test_on_failure.py`), the two importers outside the chunk
- 045, 050 (the `pyproject.toml` lines quoted below are as those cards leave them)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/producer/failure.py` (7 lines)
- `pyproject.toml`, the section `[tool.importlinter]`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `on_failure` and NOTE 14 stay in `src/substrate/producer/__init__.py`, untouched.
- No contract is removed or renamed; `ignore_imports` stays empty; no other name leaves a list.
- No test is removed, skipped or changed.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/failure.py` (removed)
- `pyproject.toml`

### Steps

1. Run `sh -c "! git grep -nE 'producer\.failure|producer import failure' -- src tests scripts research"`. It returns 0 and prints nothing when no file names the module. If it prints a line, stop: a prerequisite card has not run.
2. `git rm src/substrate/producer/failure.py`.
3. In `pyproject.toml`, in the fourth entry of `layers` of the contract "building blocks: preserve the mapped dependency layers", take one member out.

   Old, inside that string:

```
substrate.termination.recipes | substrate.producer.failure | substrate.installation.home
```

   New:

```
substrate.termination.recipes | substrate.installation.home
```

4. In `forbidden_modules` of the contract "core implementations remain closed to helpers and higher layers", delete one line.

   Old:

```toml
  "substrate.termination.recipes",
  "substrate.producer.failure",
  "substrate.installation.home",
```

   New:

```toml
  "substrate.termination.recipes",
  "substrate.installation.home",
```

5. In the `source_modules` line of the contract "general computation imports no adapters, concrete topologies, examples or research", and again in the `source_modules` line of the contract "production code imports no test support", make the same replacement once.

   Old:

```
"substrate.view.standard", "substrate.producer.failure", "substrate.record.replay",
```

   New:

```
"substrate.view.standard", "substrate.record.replay",
```

### Content assertions

- `test ! -e src/substrate/producer/failure.py` returns 0.
- `sh -c "! grep -q 'producer\.failure' pyproject.toml"` returns 0.
- `sh -c "! git grep -nE 'producer\.failure|producer import failure' -- src tests scripts research"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import importlib.util as u, substrate, substrate.producer as p; assert u.find_spec('substrate.producer.failure') is None; assert p.on_failure is substrate.on_failure"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import tomllib; c = tomllib.load(open('pyproject.toml', 'rb'))['tool']['importlinter']['contracts']; assert len(c) == 8 and len(c[0]['layers']) == 6 and c[0]['ignore_imports'] == []"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_on_failure.py tests/kernel/test_typed_topology.py tests/test_public_api.py tests/test_installed_public_examples.py -q`

The card deletes its one Python file and edits no other, so there is no changed file for `ruff` or `mypy` to check (direction 25). `lint-imports` stays: the card changes the import-linter contracts. The `--collect-only` command runs no test; it imports every test module, so an importer of the removed module fails it.

## observation contract

- `uv run --locked --extra dev --python 3.12 lint-imports` ends with the line `Contracts: 8 kept, 0 broken.`
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`producer/failure.py` is gone, nothing names `substrate.producer.failure`, the eight contracts are kept, and every command above returns 0.

## notes

- Inventory instances N1 and T4; the Architect's comment 14 ("a file named failure.py is a bit of a mislead"). `on_failure` sits beside Producer since sprint 013; with this card the misleading file name is gone. NOTE 14 stays in place: the plan removes a NOTE in the card that carries it out, and the comment also asks for one convention for error handling across the repository, which chunk 2 has yet to give the rest of the library.
- A removal is the checklist's `remove` kind (B3) and deck Settled 13; the file's history stays in git.
- The name leaves all four lists, not only the layer and the forbidden list: import-linter raises `Module 'substrate.producer.failure' does not exist.` for a source module that is not in the graph (`.venv/lib/python3.12/site-packages/importlinter/contracts/forbidden.py:178-183`).
- `--collect-only` over `tests` and `research/tests` imports every test module, so an importer the search missed fails the command.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
