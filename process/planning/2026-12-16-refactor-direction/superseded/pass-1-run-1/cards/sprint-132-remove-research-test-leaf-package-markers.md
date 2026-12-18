# Sprint 132 — `research/tests/assay/` and `research/tests/swebench/solver/` stop being packages

```yaml
---
id: 132
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `0aaa53d0`. No card before this one changes either file.

## scope

Remove `research/tests/assay/__init__.py` and `research/tests/swebench/solver/__init__.py`, two files that hold only the two-line licence header. Each folder then holds test modules that pytest imports by file name, and `research/tests/assay` stays importable by dotted name as part of a namespace package (PEP 420). The property to check: neither file exists, every test module in the two folders is still collected, and `from research.tests.assay.case_results import cr` still imports.

## prerequisites

- none. Deck order: this card runs after 131. It runs before 133, which removes the two parent markers; leaf markers go first, so that no folder is ever a package whose parent is not (deck, "Review corrections", Settled 15).

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/assay/__init__.py` (2 lines)
- `research/tests/swebench/solver/__init__.py` (2 lines)
- `conftest.py` (the repository root's; read only)
- `pyproject.toml`, section `[tool.pytest.ini_options]` (read only)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the four files above

### Invariants

- `process/signals/current.json` is not modified.
- No test module, helper module or test function changes. No file other than the two removed changes.
- The number of tests collected from `research/tests/assay` and `research/tests/swebench/solver` is the same before and after the card.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/__init__.py` (removed)
- `research/tests/swebench/solver/__init__.py` (removed)

### Steps

1. Before the change, run `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay research/tests/swebench/solver --collect-only -q` and note the count on its last line (`N tests collected`).
2. `git rm research/tests/assay/__init__.py research/tests/swebench/solver/__init__.py`.
3. Run the same command again. The count must equal the one noted in step 1.

### Content assertions

- `test ! -e research/tests/assay/__init__.py && test ! -e research/tests/swebench/solver/__init__.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "from research.tests.assay.case_results import cr, cr_verdict, floor_suite"` returns 0 (the helper module three tests import resolves through the namespace package).
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay research/tests/swebench/solver --collect-only -q` returns 0, and its count equals the count step 1 noted.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay research/tests/swebench/solver -q -m "not realmodel and not swebench_harness"`

The card removes two files and changes no Python line, so it runs no `ruff` or `mypy` command (direction 25).

## observation contract

- The pytest command reports the same passed and skipped counts as before the card; no test changes, only how pytest names the modules (`test_agency` in place of `research.tests.assay.test_agency`).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The two header-only `__init__.py` files are gone, the two folders' tests are collected and pass as before, and every command above returns 0.

## notes

- Gap A of the review ("Review corrections", new cards): direction 6, no empty files; an `__init__.py` with only a header counts as empty. Settlement 15 in the deck says why these files are removed and not filled.
- Why it works. pytest's default import mode is `prepend`. For a test file in a folder with no `__init__.py`, pytest inserts the folder into `sys.path` and imports the file under its base name, so base names must be unique (pytest, "Good Integration Practices", test discovery and import modes). `git ls-files 'tests/*.py' 'research/tests/*.py' | xargs -n1 basename | sort | uniq -d` prints only `__init__.py` and `conftest.py` at `0aaa53d0`; pytest clears `sys.modules["conftest"]` before importing a conftest that is not in a package (`_pytest/config/__init__.py`, `_importconftest`, 9.0.3), so two such conftests do not collide.
- Dotted imports of the two folders: three tests import `research.tests.assay.case_results`. The repository root is on `sys.path` in every pytest run, because the root `conftest.py` is not in a package and `prepend` inserts its folder; `python -m pytest` also puts the working folder first. `research.tests.assay` then resolves as a namespace portion. Nothing imports `research.tests.swebench.solver` by name.
- The project already works this way: `tests/` has no `__init__.py`, and `tests.support.*` and `tests.record.support` import by dotted name through namespace packages (cards 074, 075).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
