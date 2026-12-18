# Sprint 631 — `test_assay_coding.py` and `test_assay_realmodel.py` open with one plain sentence

```yaml
---
id: 631
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `4c110175` as card 524 leaves `research/tests/assay/test_assay_realmodel.py`: it changes lines 32 and 35–36, all imports, and keeps the file's length. No unbuilt card before this one changes `research/tests/assay/test_assay_coding.py`; card 494 is withdrawn, so line 59 stays `    from substrate.evaluation.assay_format import provenance_status`.

## scope

Replace the module docstrings of `research/tests/assay/test_assay_coding.py` (lines 3–9, which cite "Sprint (review cracks 1, 2, 6)") and `research/tests/assay/test_assay_realmodel.py` (lines 3–14, which cite "the Sprint-1 review") with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is the one line below, neither docstring names a sprint, both files collect, and the deterministic one passes.

## prerequisites

- 524 (changes import lines of `test_assay_realmodel.py` only, below the docstring, and keeps the file's length)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/assay/test_assay_coding.py` (151 lines)
- `research/tests/assay/test_assay_realmodel.py` (121 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; no test is removed or skipped. The `pytestmark = pytest.mark.realmodel` line stays.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_coding.py`
- `research/tests/assay/test_assay_realmodel.py`

### Steps

1. In `research/tests/assay/test_assay_coding.py`, replace lines 3–9.

   Old:

```python
"""The firewalled coding benchmark — Sprint (review cracks 1, 2, 6). Deterministic: no models.

The oracle is tested directly against a constructed record. The firewall's whole point is that a
candidate which passes the DEV tests it iterated on can still FAIL the held-out tests it is graded
on — so an overfit / leaked "win" is caught. The grading subprocess (ruff/pytest) runs for real; no
model does.
"""
```

   New:

```python
"""Tests the firewalled coding benchmark's oracle, gate and suite, with no model."""
```

   Line 4 stays blank and line 5 is then `from research.assay.coding import CodingProblem, coding_oracle, coding_suite`. The file is then 145 lines.

2. In `research/tests/assay/test_assay_realmodel.py`, replace lines 3–14.

   Old:

```python
"""Real-model coverage for the assay layer's model-bearing path (Ollama present).

The rest of the assay suite is deterministic CI (a stand-in responder), which proves the WIRING. The
one thing a stand-in cannot show is whether the metered seam captures a REAL provider's
token/latency accounting and lands it on the record as provider-truth (estimated=False) — the
Sprint-1 review flagged exactly this as "the metered glue CI can't see". These run the live local
model and assert it from the record, never from the model's words.

GATING (the repo convention): a required model ABSENT -> SKIP (names the model); model PRESENT but
the claim FAILS -> HARD FAIL (the seam did not work). Run as part of `uv run pytest`; deselect with
`pytest -m "not realmodel"`.
"""
```

   New:

```python
"""Tests that a live Ollama model's token and latency usage reaches the record and the report."""
```

   Line 4 stays blank and line 5 is then `from __future__ import annotations`. The file is then 110 lines.

### Content assertions

- `test "$(sed -n 3p research/tests/assay/test_assay_coding.py)" = "\"\"\"Tests the firewalled coding benchmark's oracle, gate and suite, with no model.\"\"\""` returns 0.
- `test "$(sed -n 3p research/tests/assay/test_assay_realmodel.py)" = "\"\"\"Tests that a live Ollama model's token and latency usage reaches the record and the report.\"\"\""` returns 0.
- `test "$(wc -l < research/tests/assay/test_assay_coding.py | tr -d ' ')" = 145 && test "$(wc -l < research/tests/assay/test_assay_realmodel.py | tr -d ' ')" = 110` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import ast, re; ds = [ast.get_docstring(ast.parse(open(p).read())) for p in ('research/tests/assay/test_assay_coding.py', 'research/tests/assay/test_assay_realmodel.py')]; assert all(d and '\n' not in d and not re.search('(?i)sprint', d) for d in ds)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_assay_coding.py research/tests/assay/test_assay_realmodel.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_assay_coding.py research/tests/assay/test_assay_realmodel.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_coding.py -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_realmodel.py --collect-only -q`

No `mypy` command: the files are under `research/`. Every test in `test_assay_realmodel.py` is marked `realmodel` and needs a live Ollama model. Collecting the file shows that it still imports and that both its tests are found, which is all a docstring change can affect.

## observation contract

- `test_assay_coding.py` passes as at `4c110175` (nine tests); `test_assay_realmodel.py` collects two tests.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file's docstring is the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-5 and G4-6. `test_assay_coding.py` was listed under "Seen outside the chunk" in `DECK-chunk-2-conformance-installation-evaluation.md`. The gap-B search of `DECK-chunk-1.md` asked for a number after "sprint", so "Sprint (review" and "Sprint-1" escaped it.
- Old paragraphs go (chunk 1 Settled 9). Each sentence is under 100 columns (`W505`).
- The fourth content assertion's `'\n'` sits inside a Python string literal in double shell quotes; the shell passes the backslash through.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
