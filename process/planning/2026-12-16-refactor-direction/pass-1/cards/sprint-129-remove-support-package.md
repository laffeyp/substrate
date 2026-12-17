# Sprint 129 — the `_support` package is removed

```yaml
---
id: 129
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `93d58d4c` as sprints 001–128 leave it.

## scope

Remove `src/substrate/_support/__init__.py`, the last file of the `_support` package (two licence lines, no import, no `__all__`), and take `substrate._support` out of the four contract lists and the one comment line of `pyproject.toml` that name it. The property to check: the folder `src/substrate/_support/` is gone, nothing names the package, and `lint-imports` reports 8 contracts kept.

## prerequisites

- 118, 119, 120 (the six `_support` modules are gone)
- 014, 117 (the `pyproject.toml` lines quoted below are as those cards leave them)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/_support/__init__.py` (2 lines)
- `pyproject.toml`, lines 175–183 (the comment above `[tool.importlinter]`) and the eight contracts

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `substrate.testing_support` is a different package; every line of `pyproject.toml` that names it stays as it is.
- No contract is removed or renamed; `ignore_imports` stays empty; no other name leaves a list.
- No test is removed, skipped or changed.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/_support/__init__.py` (removed; the folder goes)
- `pyproject.toml`

### Steps

1. Run `sh -c "! git grep -nE 'substrate\._support|\.\._support|from \._support|import _support' -- src tests scripts research"`. It returns 0 and prints nothing when no file names the package. If it prints a line, stop: a prerequisite card has not run.
2. `git rm src/substrate/_support/__init__.py`.
3. Git no longer tracks anything in `src/substrate/_support/`; if the folder is still on disk it holds only an untracked `__pycache__`. Run `sh -c 'd=src/substrate/_support; if [ -d "$d" ]; then rm -rf "$d/__pycache__" && rmdir "$d"; fi'`. It returns 0 when the folder is absent or has been removed. `rmdir` refuses a folder that holds anything else; if it refuses, stop and report what the folder holds.
4. In `pyproject.toml`, in the comment above `[tool.importlinter]`, change one line.

   Old:

```toml
# Runtime and _support contain only core modules and are protected as complete packages.
```

   New:

```toml
# Runtime contains only core modules and is protected as a complete package.
```

5. The last entry of `layers` in the contract "building blocks: preserve the mapped dependency layers" loses its first member.

   Old start of the string:

```
  "substrate._support : substrate.exceptions : substrate.limits :
```

   New start of the string:

```
  "substrate.exceptions : substrate.limits :
```

6. In `source_modules` of the contract "core implementations remain closed to helpers and higher layers", delete the first line.

   Old:

```toml
source_modules = [
  "substrate._support",
  "substrate.exceptions",
```

   New:

```toml
source_modules = [
  "substrate.exceptions",
```

7. In the `source_modules` line of the contract "general computation imports no adapters, concrete topologies, examples or research", and again in the `source_modules` line of the contract "production code imports no test support", make the same replacement once.

   Old:

```
"substrate.record", "substrate._support", "substrate.exceptions",
```

   New:

```
"substrate.record", "substrate.exceptions",
```

### Content assertions

- `test ! -e src/substrate/_support` returns 0.
- `sh -c "! grep -qE 'substrate\._support|Runtime and _support' pyproject.toml"` returns 0.
- `grep -c 'substrate\.testing_support' pyproject.toml` prints `3`, and `grep -c 'src/substrate/testing_support' pyproject.toml` prints `1`.
- `sh -c "! git grep -nE 'substrate\._support|\.\._support|from \._support|import _support' -- src tests scripts research"` returns 0.
- `sh -c "! find src/substrate -maxdepth 1 -size 0 | grep -q ."` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import importlib.util as u, substrate; assert u.find_spec('substrate._support') is None; assert len(substrate.__all__) == 117 and all(hasattr(substrate, n) for n in substrate.__all__)"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import tomllib; c = tomllib.load(open('pyproject.toml', 'rb'))['tool']['importlinter']['contracts']; L = c[0]['layers']; bottom = [m.strip() for m in L[-1].split(':')]; assert len(c) == 8 and len(L) == 6 and bottom[0] == 'substrate.exceptions' and len(bottom) == 26; src = c[1]['source_modules']; assert src[0] == 'substrate.exceptions' and len(src) == 26; assert not any('_support' in m and 'testing_support' not in m for i in range(8) for k in ('layers', 'source_modules', 'forbidden_modules') for m in c[i].get(k, []))"` returns 0.
- `sh -c 'for d in _support predicate producer trigger view; do test ! -e "src/substrate/$d" || exit 1; done; for m in predicate producer trigger view embedded exceptions limits names encoding; do test -f "src/substrate/$m.py" || exit 1; done'` returns 0. (The five folders this chunk removes are gone, and the nine root modules it makes are files.)

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/record tests/test_public_api.py tests/command_line tests/conformance/test_conformance.py tests/test_installed_public_examples.py -q`
- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf`

## observation contract

- `uv run --locked --extra dev --python 3.12 lint-imports` ends with the line `Contracts: 8 kept, 0 broken.`
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

The `_support` folder is gone, `pyproject.toml` names it nowhere, the eight contracts are kept, and every command above returns 0.

## notes

- Inventory instances E2 and D2 (an `__init__.py` that holds only licence lines counts as empty; "A folder with nothing to state is not a package"), and T4; deck, Settled 3 and 13. Each of the package's six pieces sits with the part it serves since sprints 001–009.
- The counts in the seventh assertion: sprint 117 left 27 members in the bottom layer and 27 in the closed-core source list; each loses `substrate._support`.
- `substrate.testing_support` is named on three lines of `pyproject.toml` (the second layer, the forbidden list of the closed-core contract, and the forbidden list of "production code imports no test support"), and its folder on a fourth, the per-file ignore for `S101`; the third assertion holds all four.
- A `__pycache__` folder is untracked and ignored (`.gitignore:1`); step 3 removes the one inside `_support/` so that the folder itself can go.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
