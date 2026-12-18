# Sprint 133 — `research/tests/` and `research/tests/swebench/` stop being packages

```yaml
---
id: 133
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `0aaa53d0`. No card before this one changes either file.

## scope

Remove `research/tests/swebench/__init__.py` and `research/tests/__init__.py`, two files that hold only the two-line licence header. The property to check: neither file exists, every test under `research/tests` is still collected, and `from research.tests.assay.case_results import cr` still imports.

## prerequisites

- 132 (the two leaf markers under these folders are gone first)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/__init__.py` (2 lines)
- `research/tests/__init__.py` (2 lines)
- `research/tests/conftest.py` (read only; it keeps working as a conftest outside a package)
- `conftest.py` (the repository root's; read only)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the four files above

### Invariants

- `process/signals/current.json` is not modified.
- No test module, helper module, conftest or test function changes. No file other than the two removed changes.
- The number of tests collected from `research/tests` is the same before and after the card.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/__init__.py` (removed)
- `research/tests/__init__.py` (removed)

### Steps

1. Before the change, run `uv run --locked --extra dev --python 3.12 python -m pytest research/tests --collect-only -q` and note the count on its last line.
2. `git rm research/tests/swebench/__init__.py research/tests/__init__.py`.
3. Run the same command again. The count must equal the one noted in step 1.

### Content assertions

- `test ! -e research/tests/swebench/__init__.py && test ! -e research/tests/__init__.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "from research.tests.assay.case_results import cr, cr_verdict, floor_suite"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests --collect-only -q` returns 0, and its count equals the count step 1 noted.
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q` returns 0 (the two conftests outside a package, `tests/conftest.py` and `research/tests/conftest.py`, load in one session).

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests -q -m "not realmodel and not swebench_harness"`

The card removes two files and changes no Python line, so it runs no `ruff` or `mypy` command (direction 25).

## observation contract

- The pytest command reports the same passed and skipped counts as before the card. The `swebench_harness` tests stay skipped by `research/tests/conftest.py` unless `SWEBENCH_HARNESS_ENABLE=1`, as before.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`research/tests/` and `research/tests/swebench/` hold no `__init__.py`, every research test is collected and passes as before, and every command above returns 0.

## notes

- Gap A of the review; deck Settled 15.
- `research/tests/conftest.py` is no longer in a package. pytest then imports it as `conftest` with its folder prepended to `sys.path`, and clears any earlier `conftest` module first (`_pytest/config/__init__.py`, `_importconftest`, 9.0.3). The root `conftest.py` and `tests/conftest.py` are imported the same way today.
- With `research/tests` on `sys.path`, the folder `research/tests/swebench/` can answer a bare `import swebench` as a namespace package when the optional `swebench` distribution is not installed. One line in the tree imports it bare: `research/swebench/harness.py:117`, `from swebench.harness import run_evaluation`, inside `run_swebench`, reached only by the opt-in `swebench_harness` tier. Without the distribution it raises `ModuleNotFoundError` either way (naming `swebench.harness` in place of `swebench`). With the distribution installed, the installed regular package wins: a folder without `__init__.py` is only recorded as a namespace portion while the scan of `sys.path` goes on, and a regular package found at any later entry is returned in its place (PEP 420, "Specification"). No test in the default run reaches the line.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
