# Sprint 134 — `research/` and `tests/support/` stop being packages

```yaml
---
id: 134
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `0aaa53d0`. No card before this one changes either file.

## scope

Remove `research/__init__.py`, which holds only the two-line licence header, and `tests/support/__init__.py`, which holds the header and a one-line docstring. Both folders then import as namespace packages (PEP 420), as `tests/`, `research/swebench/` and `research/scripts/` already do. The property to check: neither file exists, `research.assay`, `research.swebench` and `research.assay.coding_problems` import, every `tests.support` module imports, and every test module is still collected.

## prerequisites

- 133 (`research/tests/` is no longer a package, so no package sits below `research/` but `research/assay/` and its subpackages, which import from the repository root)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/__init__.py` (2 lines)
- `tests/support/__init__.py` (3 lines)
- `conftest.py` (the repository root's; read only)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the three files above

### Invariants

- `process/signals/current.json` is not modified.
- No module under `research/` or `tests/support/` changes. No file other than the two removed changes.
- `pyproject.toml` is not changed. Its import contracts name `research` only as a forbidden external module, which nothing in `src/substrate` imports; `[tool.mypy] files` is `["src/substrate"]`.

## artifact contract

### Files created

- none

### Files modified

- `research/__init__.py` (removed)
- `tests/support/__init__.py` (removed)

### Steps

1. Before the change, run `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q` and note the count on its last line.
2. `git rm research/__init__.py tests/support/__init__.py`.
3. Run the same command again. The count must equal the one noted in step 1.

### Content assertions

- `test ! -e research/__init__.py && test ! -e tests/support/__init__.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import research, research.assay, research.swebench, research.assay.coding_problems; assert research.__file__ is None and list(research.__path__)"` returns 0 (`research` is a namespace package and its regular subpackages import).
- `uv run --locked --extra dev --python 3.12 python -c "import importlib, pathlib; [importlib.import_module('tests.support.' + p.stem) for p in sorted(pathlib.Path('tests/support').glob('*.py'))]"` returns 0 (every module in `tests/support/` imports by dotted name).
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q` returns 0, and its count equals the count step 1 noted.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay tests/kernel tests/library tests/record tests/agents -q -m "not realmodel and not swebench_harness"`

The card removes two files and changes no Python line, so it runs no `ruff` or `mypy` command (direction 25).

## observation contract

- The pytest command reports the same passed and skipped counts as before the card. These folders hold the tests that import `research.assay.*` and `tests.support.*`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`research/` and `tests/support/` hold no `__init__.py`, everything that imports from them still imports, and every command above returns 0.

## notes

- Gap A of the review; deck Settled 15.
- The repository root is on `sys.path` in every pytest run: the root `conftest.py` is in no package, so pytest's `prepend` mode inserts its folder, and `python -m pytest` puts the working folder first as well. `scripts/gen_fixture_records.py`, `gen_topology_records.py` and `gen_walkthrough_records.py` insert the root themselves. A namespace package needs nothing more.
- 40 tracked files import `tests.support.<module>`. Their dotted path does not change; `tests` is already a namespace package (there is no `tests/__init__.py`).
- The one-line docstring of `tests/support/__init__.py` ("Shared test helpers, imported as `from tests.support.<module> import ...`.") goes with the file; each helper module carries its own description.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
