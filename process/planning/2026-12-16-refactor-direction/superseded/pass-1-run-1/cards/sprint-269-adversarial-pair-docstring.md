# Sprint 269 — the adversarial-pair example opens with one plain sentence

```yaml
---
id: 269
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes `src/substrate/examples/adversarial_pair.py`.

## scope

Replace the module docstring of `src/substrate/examples/adversarial_pair.py` (lines 3–24, which cite "Wave 13", "Stage 5 of the substrate refactor" and "design review r3") with one plain sentence saying what the file does. The property to check: the module docstring is one line, equal to the sentence below, and `tests/examples/test_adversarial_pair.py` passes.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/adversarial_pair.py` (169 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed. The file has no NOTE comment.
- No line after the docstring changes. No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/adversarial_pair.py`

### Steps

1. Replace lines 3–24 (22 lines) with one line.

   Old (first and last lines of the block; every line from 3 to 24 goes):

```python
"""Adversarial pair topology — writer vs vulnerability-finder, bounded refinement (Wave 13).
...
differ).
"""
```

   New:

```python
"""A writer and a vulnerability finder refine an artifact, for a bounded number of attempts."""
```

   Line 4 is then the blank line that was line 25, and line 5 is `from __future__ import annotations`. The file becomes 148 lines.

### Content assertions

- `sed -n 3p src/substrate/examples/adversarial_pair.py` prints `"""A writer and a vulnerability finder refine an artifact, for a bounded number of attempts."""`.
- `sed -n 5p src/substrate/examples/adversarial_pair.py` prints `from __future__ import annotations`.
- `test "$(wc -l < src/substrate/examples/adversarial_pair.py | tr -d ' ')" = 148` returns 0.
- `sh -c "! grep -nE 'Wave|Stage 5|design review' src/substrate/examples/adversarial_pair.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/adversarial_pair.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/adversarial_pair.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/adversarial_pair.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_adversarial_pair.py -q`

## observation contract

- No record changes by design: a Producer's fingerprint in the record is its `qualname` (first event of `adversarial_pair/records/ci_mode.record`), not its source text. The record comparison runs at chunk close (checklist G).

## done criteria

The file opens, after the license header, with one plain sentence saying what it does, and every command above returns 0.

## notes

- `tests/examples/test_real_model_demos.py` also imports the module; it runs against a live Ollama model when present and is left to chunk close.
- The sentence says what the file does when pass 1 ends (DECK-chunk-1 Settled 9); 95 columns, under `max-doc-length = 100`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
