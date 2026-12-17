# Sprint 168 — the applier and firewall-parser tests open with one plain sentence

```yaml
---
id: 168
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes `research/tests/swebench/solver/test_swebench_applier.py` or `research/tests/swebench/solver/test_swebench_firewall_parser.py`.

## scope

Replace the module docstrings of `research/tests/swebench/solver/test_swebench_applier.py` (which cites sprint 135, "§4b" and "KIT_DIARY 11") and `research/tests/swebench/solver/test_swebench_firewall_parser.py` (which cites sprint 142) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their 30 tests.

## prerequisites

- none
- Deck order: after 167.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/solver/test_swebench_applier.py` (164 lines)
- `research/tests/swebench/solver/test_swebench_firewall_parser.py` (174 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; no import, test or helper changes, the instance id `"test__sprint-142"` in `_instance` of `test_swebench_firewall_parser.py` (line 24 before the card) included: it is test data, not a citation. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/solver/test_swebench_applier.py`
- `research/tests/swebench/solver/test_swebench_firewall_parser.py`

### Steps

1. In `research/tests/swebench/solver/test_swebench_applier.py`, replace lines 3–9.

   Old:

```python
"""Observation contract for the SEARCH/REPLACE applier (sprint 135, gate #2).

The applier is DETERMINISTic given (candidate text, repo state), so its observation contract is an
ordinary unit test (design §4b / KIT_DIARY 11). Real git repos in tmp; asserts on the structured
result
+ the produced model_patch + the on-disk bytes. Every tier and every reject path is exercised.
"""
```

   New:

```python
"""Tests the SEARCH/REPLACE applier on real git repositories, every match tier and reject path."""
```

   The file is then 158 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/tests/swebench/solver/test_swebench_firewall_parser.py`, replace lines 3–12.

   Old:

```python
"""Sprint 142 — firewall_check parses test ids and MUST fail closed on unparseable ones.

The unittest/django test-id branch (matching `test_func (module.sub.Class)`) previously returned
True on parse failure with the reasoning "condition 1 still guards" — but condition 1 checks
patch/test_patch FILE intersection, not held-out test-id resolution, so an unparseable FAIL_TO_PASS
id silently admitted an instance whose held-out tests could not be verified to be added by
test_patch. That is fail-open on a security check. Sprint 142 flips the default: an unparseable id
is treated as "not in test_patch" (a leak), so firewall_check surfaces it and the caller excludes
the instance.
"""
```

   New:

```python
"""Tests that firewall_check resolves held-out test ids and fails closed on ids it cannot."""
```

   The file is then 165 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/tests/swebench/solver/test_swebench_applier.py` prints `"""Tests the SEARCH/REPLACE applier on real git repositories, every match tier and reject path."""`.
- `sed -n 3p research/tests/swebench/solver/test_swebench_firewall_parser.py` prints `"""Tests that firewall_check resolves held-out test ids and fails closed on ids it cannot."""`.
- `test "$(wc -l < research/tests/swebench/solver/test_swebench_applier.py)" -eq 158 && test "$(wc -l < research/tests/swebench/solver/test_swebench_firewall_parser.py)" -eq 165` returns 0.
- `sh -c "! grep -qiE 'sprint 1|§|KIT_DIARY' research/tests/swebench/solver/test_swebench_applier.py research/tests/swebench/solver/test_swebench_firewall_parser.py"` returns 0.
- `grep -cE '^(async )?def test_' research/tests/swebench/solver/test_swebench_applier.py` prints `17`; the same for `research/tests/swebench/solver/test_swebench_firewall_parser.py` prints `13`.
- `head -1 research/tests/swebench/solver/test_swebench_applier.py research/tests/swebench/solver/test_swebench_firewall_parser.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/solver/test_swebench_applier.py research/tests/swebench/solver/test_swebench_firewall_parser.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/solver/test_swebench_applier.py research/tests/swebench/solver/test_swebench_firewall_parser.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/solver/test_swebench_applier.py research/tests/swebench/solver/test_swebench_firewall_parser.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `30 passed` (17 and 13), as at `76feb96b`. The applier tests make git repositories under `tmp_path`; no network or Docker is used.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 29 and 30 of the list in `DECK-chunk-1.md`, the last two of this card range; card 169 takes entries 31 and 32. The sentence says what the file tests when pass 1 ends (deck Settled 9); the sprint, section and diary citations go.
- The negative grep asks for `sprint 1` (a sprint number), not the bare word, because `"test__sprint-142"` stays in the firewall test's data.
- `W505` holds docstrings to 100 columns; the new lines are 98 and 93 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
