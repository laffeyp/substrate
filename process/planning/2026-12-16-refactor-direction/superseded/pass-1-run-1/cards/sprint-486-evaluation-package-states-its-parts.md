# Sprint 486 — `evaluation/__init__.py` states its one part

```yaml
---
id: 486
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: package statement. Written against substrate `4c110175`. No card before this one changes `src/substrate/evaluation/__init__.py` or `src/substrate/evaluation/assay_format.py`; card 485, which moved `assay_format.py` to the package root, is withdrawn (plan, pass 1: the evaluation formats stay in `evaluation/` until pass 5 moves them out with the research code).

## scope

Replace `src/substrate/evaluation/__init__.py`, which holds the license header, a blank line and the NOTE comment 17, with a file that opens with one plain sentence, imports its submodule `assay_format` and lists it in `__all__`. The property to check: `substrate.evaluation.__all__ == ["assay_format"]`, `substrate.evaluation.assay_format` is the module at `src/substrate/evaluation/assay_format.py`, and the file holds no `NOTE`.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/evaluation/__init__.py` (5 lines)
- `src/substrate/evaluation/assay_format.py` (115 lines; read only)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed.
- `src/substrate/evaluation/assay_format.py` is not changed; it stays where it is.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/evaluation/__init__.py`

### Steps

1. Replace lines 3–5 of `src/substrate/evaluation/__init__.py`:

```python

# NOTE: Why are there so many empty inits? what rules are we breaking? Then why is this called
# evaluation, what could it be called that is better.
```

   with:

```python
"""The file formats of the research assays: cells, meta, report and cases files, and verdicts."""

from . import assay_format

__all__ = ["assay_format"]
```

   The file is then 7 lines.

### Content assertions

- `test "$(sed -n 3p src/substrate/evaluation/__init__.py)" = '"""The file formats of the research assays: cells, meta, report and cases files, and verdicts."""'` returns 0.
- `test "$(wc -l < src/substrate/evaluation/__init__.py | tr -d ' ')" = 7` returns 0.
- `sh -c "! grep -q NOTE src/substrate/evaluation/__init__.py"` returns 0.
- `test -f src/substrate/evaluation/assay_format.py && test ! -e src/substrate/assay_format.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.evaluation as e, substrate.evaluation.assay_format as m; assert e.__all__ == ['assay_format'] and e.assay_format is m and m.__file__.endswith('evaluation/assay_format.py')"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/evaluation/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/evaluation/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/evaluation/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_cells.py research/tests/swebench/test_assay_swebench.py -q`

## observation contract

- The pytest command passes as at `4c110175`; both modules import `substrate.evaluation.assay_format`, which now loads through the package's `__init__.py`.
- No record changes by design. The full suite, `lint-imports` and the project-wide gates run at chunk close (checklist G), not by this card (direction 25). The card changes no import-linter contract.

## done criteria

`substrate.evaluation` states its one part, the NOTE comment is gone, and every command above returns 0.

## notes

- Inventory instances E3 (an `__init__.py` with no import and no `__all__`) and N2 (comment 17). The plan's "Names" table: `evaluation/` "Stays until pass 5, then leaves the package with the research code that uses it"; its layout section puts "the evaluation formats" with "the command line and the research code that use them". So the module is not moved here, and the package's name is settled by that move, not by a rename in pass 1. The NOTE comment goes: comment 17's first question is answered by this file no longer being empty, its second by the plan's placement (plan, "The NOTE comments": a card moves or removes them like any other line).
- `assay_format.py` imports only the standard library, so importing it from the package's `__init__.py` adds no cycle.
- `from . import assay_format` with `__all__` is an explicit re-export under `mypy --strict` (PEP 484, "Stub Files"), as Settled 6 of `DECK-chunk-1.md` requires.
- The sentence line is 97 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
