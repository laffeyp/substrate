# Sprint 448 — the tests of the shared modules and the guides move to `tests/`

---
id: 448
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `tests/kernel/test_error_hierarchy.py` to `tests/test_exceptions.py`, `tests/record/test_encoding.py` to `tests/test_encoding.py` and `tests/library/test_guides_import.py` to `tests/test_guides_import.py`, and change the one path the move breaks. The checkable property: pytest collects 13 tests from the three files before and after, they pass, and `tests/kernel/` and `tests/library/` hold no tracked file.

## prerequisites

- 441, 442, 443, 444, 445, 446 (they empty `tests/kernel/` and `tests/library/` of their other files)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Tests (rule 10)"
- `tests/library/test_guides_import.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no test is removed, skipped or weakened
- no line changes except the one below

## artifact contract

### Files created

- none

### Files modified

- three files move to `tests/`; `test_error_hierarchy.py` takes the name `test_exceptions.py`

### Edits

**1.** Before the move, this returns 0:

```sh
sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/kernel/test_error_hierarchy.py tests/record/test_encoding.py tests/library/test_guides_import.py | grep -c "::")" = 13'
```

**2.** Move:

```sh
git mv tests/kernel/test_error_hierarchy.py tests/test_exceptions.py
git mv tests/record/test_encoding.py tests/test_encoding.py
git mv tests/library/test_guides_import.py tests/test_guides_import.py
```

**3.** In `tests/test_guides_import.py` (line 15 before card 248), old:

```python
DOCS = Path(__file__).resolve().parents[2] / "docs"
```

New:

```python
DOCS = Path(__file__).resolve().parents[1] / "docs"
```

### Content assertions

Each returns 0.

- `sh -c 'test -z "$(git ls-files tests/kernel tests/library)"'`
- `grep -qxF 'DOCS = Path(__file__).resolve().parents[1] / "docs"' tests/test_guides_import.py`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/test_exceptions.py tests/test_encoding.py tests/test_guides_import.py | grep -c "::")" = 13'`
- `RUN ruff check tests/test_exceptions.py tests/test_encoding.py tests/test_guides_import.py`
- `RUN ruff format --check tests/test_exceptions.py tests/test_encoding.py tests/test_guides_import.py`
- `RUN ruff check --config ruff-form.toml tests/test_exceptions.py tests/test_encoding.py tests/test_guides_import.py`
- `RUN pytest tests/test_exceptions.py tests/test_encoding.py tests/test_guides_import.py`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The three files sit at the top of `tests/`, 13 tests are collected, all pass, and the two old folders are empty in git.

## notes

`test_exceptions.py` tests `substrate/exceptions.py` and `test_encoding.py` tests `substrate/encoding.py`, the top modules. A `tests/kernel/` or `tests/library/` folder that stays on disk holds only `__pycache__`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] One concept; a folder move may exceed two files.
