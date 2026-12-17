# Sprint 137 — `research/assay/coding_problems/__init__.py` lists its public name and opens with one sentence

```yaml
---
id: 137
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `0aaa53d0`. No card before this one changes the file.

## scope

Give `research/assay/coding_problems/__init__.py` an `__all__` naming `coding_problem_bank`, the one name the package offers, and replace its eight-line module docstring, which names a test path that does not exist (`tests/test_coding_problems.py`), with one plain sentence. The property to check: `research.assay.coding_problems.__all__ == ["coding_problem_bank"]`, the docstring is one line, and the five importers still import.

## prerequisites

- 134 (`research/` is a namespace package; this package is unaffected, and the card runs after it in deck order)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/assay/coding_problems/__init__.py` (30 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- The seven imports and `coding_problem_bank` are not changed. No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/coding_problems/__init__.py`

### Steps

1. Replace lines 3–11, the module docstring, from `"""A curated, PRE-REGISTERED bank of firewalled coding problems — breadth for the coding claims.` to the closing `"""` on its own line, with this one line:

```python
"""The bank of coding problems the assay grades, with dev and held-out tests per problem."""
```

   The file is then 22 lines; the blank line and `from research.assay.coding import CodingProblem` follow it unchanged.
2. After the last import, `from research.assay.coding_problems.strings import string_problems`, and before the two blank lines above `def coding_problem_bank() -> list[CodingProblem]:`, add one blank line and this line:

```python
__all__ = ["coding_problem_bank"]
```

   The file is then 24 lines.
3. `uv run --locked --extra dev --python 3.12 ruff format research/assay/coding_problems/__init__.py`.

### Content assertions

- `sed -n 3p research/assay/coding_problems/__init__.py` prints `"""The bank of coding problems the assay grades, with dev and held-out tests per problem."""`.
- `grep -c '^__all__ = \["coding_problem_bank"\]$' research/assay/coding_problems/__init__.py` prints `1`.
- `sh -c "! grep -q 'tests/test_coding_problems.py' research/assay/coding_problems/__init__.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import research.assay.coding_problems as c, research.assay.cells; assert c.__all__ == ['coding_problem_bank'] and len(c.coding_problem_bank()) > 0"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/assay/coding_problems/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay/coding_problems/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_coding_problems.py research/tests/assay/test_assay_coding.py research/tests/assay/test_assay_cells.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: `[tool.mypy] files` is `["src/substrate"]`, and the changed file is under `research/`.

## observation contract

- The pytest command reports the same passed and skipped counts as before the card; the three test files are the ones that import `coding_problem_bank`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The package's `__init__.py` imports its parts, lists `coding_problem_bank` in `__all__`, opens with one plain sentence, and every command above returns 0.

## notes

- Gap A of the review: this is the one file of the eleven the search printed that has imports and code but no `__all__`, so it is given its list rather than removed (deck Settled 15). It is also an instance of gap B (its docstring names `tests/test_coding_problems.py`; the test is `research/tests/assay/test_coding_problems.py`), settled here because the card refills the file (deck Settled 5).
- Importers of `coding_problem_bank`: `research/assay/cells.py:31`, `research/scripts/bench_coding.py:47`, `research/tests/assay/test_assay_cells.py:220`, `research/tests/assay/test_assay_coding.py:12`, `research/tests/assay/test_coding_problems.py:17`. None changes.
- The pre-registration and firewall the old docstring described are the test's to check and the assay documents' to state; the sentence says what the module holds (deck Settled 9).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
