# Sprint 136 — `tests/examples/` and `tests/examples/spec_references/` stop being packages

```yaml
---
id: 136
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `0aaa53d0`. No card before this one changes either file.

## scope

Remove `tests/examples/spec_references/__init__.py` and `tests/examples/__init__.py`, two files that hold only the two-line licence header. `tests/examples` then imports as a namespace package (PEP 420). The property to check: neither file exists, `from tests.examples.code_evolution_task import GENOME, TASK` still imports, and every test under `tests/examples` is still collected.

## prerequisites

- 135 (the two other leaf markers under `tests/examples/` are gone first)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/spec_references/__init__.py` (2 lines)
- `tests/examples/__init__.py` (2 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- No test module, helper module or test function changes. No file other than the two removed changes.
- The number of tests collected from `tests/examples` is the same before and after the card.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/spec_references/__init__.py` (removed)
- `tests/examples/__init__.py` (removed)

### Steps

1. Before the change, run `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples --collect-only -q` and note the count on its last line.
2. `git rm tests/examples/spec_references/__init__.py tests/examples/__init__.py`.
3. Run the same command again. The count must equal the one noted in step 1.

### Content assertions

- `test ! -e tests/examples/spec_references/__init__.py && test ! -e tests/examples/__init__.py` returns 0.
- `sh -c "git ls-files 'tests/*__init__.py' | grep -q . && exit 1 || exit 0"` returns 0 (no `__init__.py` is left under `tests/`).
- `uv run --locked --extra dev --python 3.12 python -c "from tests.examples.code_evolution_task import GENOME, TASK"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples --collect-only -q` returns 0, and its count equals the count step 1 noted.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples -q -m "not realmodel and not swebench_harness"`

The card removes two files and changes no Python line, so it runs no `ruff` or `mypy` command (direction 25).

## observation contract

- The pytest command reports the same passed and skipped counts as before the card.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

No `__init__.py` is left under `tests/`, `tests.examples.code_evolution_task` still imports, the example tests are collected and pass as before, and every command above returns 0.

## notes

- Gap A of the review; deck Settled 15.
- Two tests import `tests.examples.code_evolution_task`: `tests/examples/test_code_evolution_declared.py:20` and `tests/examples/code_evolution/test_code_evolution_join.py:15`. The repository root is on `sys.path` in every pytest run (the root `conftest.py` is in no package), so the path resolves through the namespace packages `tests` and `tests.examples`.
- Before this card pytest names the modules of `tests/examples/` as `examples.<name>`, with `tests/` as their root; after it, by base name. `tests/examples/` holds the folders `code_evolution/`, `conversation/` and `spec_references/`, whose names a bare import could reach once the folder is on `sys.path`; `git grep -nE '^\s*(import|from) (code_evolution|conversation|spec_references|examples)\b' -- '*.py'` prints nothing at `0aaa53d0`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
