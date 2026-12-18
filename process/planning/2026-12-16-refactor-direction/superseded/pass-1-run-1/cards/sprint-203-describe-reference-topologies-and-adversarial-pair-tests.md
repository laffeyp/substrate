# Sprint 203 — `tests/examples/spec_references/test_reference_topologies.py` and `tests/examples/test_adversarial_pair.py` open with one plain sentence

```yaml
---
id: 203
status: pending
phase: 1
pass_kind: docs
---
```

Kind: describe (module docstring only). Written against substrate `76feb96b`. No card of 054–108 changes either file.

## scope

Replace the module docstring of `tests/examples/spec_references/test_reference_topologies.py` (lines 3–11) and of `tests/examples/test_adversarial_pair.py` (line 3) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: line 3 of each file is exactly the new one-line docstring, the license header on lines 1–2 is unchanged, and both files still collect and pass the same tests.

## prerequisites

- none. Deck order: this card runs after 202.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/spec_references/test_reference_topologies.py` (173 lines)
- `tests/examples/test_adversarial_pair.py` (37 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the module docstring changes in each file; lines 1–2 (the license header) and every line after the docstring stay as they are.
- No test is removed, skipped or renamed: `test_reference_topologies.py` keeps its four test functions and `test_adversarial_pair.py` its two.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/spec_references/test_reference_topologies.py`
- `tests/examples/test_adversarial_pair.py`

### Steps

1. In `tests/examples/spec_references/test_reference_topologies.py`, replace lines 3–11 with one line.

   Old lines 3–11:

```python
"""Reference topologies R-1/R-2/R-3 — CI MODE (product §8).

These run the three reference topologies with DETERMINISTIC stand-in Producers (no network,
reproducible) and assert the wiring each topology exists to exercise. CI mode proves the
WIRING and gates every commit; it deliberately does NOT stand in for the walkthrough (the
spec is explicit that CI mode alone "sanitizes away the thing each topology exists to
demonstrate" — the real adjudication/overlap is the walkthrough, run separately against
local LLMs and documented in docs/walkthroughs/). Here we assert structure: the right events
appear on the record in the right relationships."""
```

   New line 3:

```python
"""Tests the ensemble, pipeline and composed code-synthesis reference topologies in CI mode."""
```

2. In `tests/examples/test_adversarial_pair.py`, replace line 3.

   Old line 3:

```python
"""Adversarial pair — CI structural + bound + determinism tests (Wave 13)."""
```

   New line 3:

```python
"""Tests that the adversarial pair refinement loop is bounded and deterministic."""
```

After the steps, `test_reference_topologies.py` has 165 lines and `test_adversarial_pair.py` 37.

### Content assertions

- `grep -cxF '"""Tests the ensemble, pipeline and composed code-synthesis reference topologies in CI mode."""' tests/examples/spec_references/test_reference_topologies.py` prints `1`.
- `grep -cxF '"""Tests that the adversarial pair refinement loop is bounded and deterministic."""' tests/examples/test_adversarial_pair.py` prints `1`.
- `sed -n 5p tests/examples/spec_references/test_reference_topologies.py` prints `import pytest`.
- `sed -n 5p tests/examples/test_adversarial_pair.py` prints `import pytest`.
- `grep -c '^# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0$' tests/examples/spec_references/test_reference_topologies.py tests/examples/test_adversarial_pair.py` prints `1` for each file.
- `sh -c "! grep -nE '§|Wave|docs/walkthroughs' tests/examples/spec_references/test_reference_topologies.py tests/examples/test_adversarial_pair.py"` returns 0.
- `grep -cE '^(async )?def test_' tests/examples/spec_references/test_reference_topologies.py` prints `4`.
- `grep -cE '^(async )?def test_' tests/examples/test_adversarial_pair.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/spec_references/test_reference_topologies.py tests/examples/test_adversarial_pair.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/spec_references/test_reference_topologies.py tests/examples/test_adversarial_pair.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/spec_references/test_reference_topologies.py tests/examples/test_adversarial_pair.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command above reports `6 passed` (run at `76feb96b`).
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its license header, with the one-sentence docstring above, the two files pass their six tests, and every command above returns 0.

## notes

- Gap-B entries 99 and 100: `test_reference_topologies.py` cites "§", `test_adversarial_pair.py` cites "wave 1" (from "Wave 13").
- Line 14 of `test_reference_topologies.py` (`from msgspec import Struct  # noqa: F401 ...`) carries a trailing `noqa` comment; it is not a NOTE comment and is not touched.
- Cards 071–073 change the example modules this test imports, not this test file.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
