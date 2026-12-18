# Sprint 633 — `research/assay/preregistration.py` and `scripts/gen_topology_records.py` open with one plain sentence

```yaml
---
id: 633
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Replace the module docstrings of `research/assay/preregistration.py` (lines 3–31, which cite "the roadmap round-3 fold" and the path `assay/cells.py:79-105`) and `scripts/gen_topology_records.py` (lines 3–13, which cite the product decision "D-8") with one plain sentence each, saying what the file does. The property to check: each file's module docstring is the one line below, and the tests that import or name the two files pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/assay/preregistration.py` (198 lines)
- `scripts/gen_topology_records.py` (56 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change. The error messages inside `load_preregistration` (lines 109 and 129–130, naming the template and Kapoor & Narayanan 2024) stay: they are behavior, not docstring (`DECK-chunk-2-record.md`, Settled R6).

## artifact contract

### Files created

- none

### Files modified

- `research/assay/preregistration.py`
- `scripts/gen_topology_records.py`

### Steps

1. In `research/assay/preregistration.py`, replace lines 3–31.

   Old:

```python
"""Pre-registration gate for confirmatory assay runs —

A confirmatory run is a bet with pre-declared stakes.
`docs/benchmarking/benchmarking-preregistration-template.md` (18 sections) states the discipline:
copy the template, fill every field, commit the file BEFORE the first arm executes, and never edit
it in place. `provenance_status` at `assay/cells.py:79-105` verifies AFTER the fact that the meta
sidecar wasn't tampered; this module refuses to WRITE cells unless a matching pre-registration is on
disk and the arms the runner is about to build match the arms the pre-reg declared.

The gate has three checks. Any failure raises `PreregistrationViolation` and the runner exits
before touching disk:

  1. **Presence.** `.preg.json` exists at the declared path and parses as JSON.
  2. **Arms match.** The pre-reg's `arms_hash` equals `arms_fingerprint(arms)` computed over the
     arm structure the runner just built. A rename or a reroll (adding N=5 where the pre-reg said
     N=3) fails here.
  3. **Comparator.** The pre-reg carries a non-empty `comparator: {source, split, model,
     resolve_rate}` block. A confirmatory number without a public anchor is unreadable (per Kapoor &
     Narayanan 2024's "AI Agents That Matter"); the roadmap round-3 fold made this a hard
     requirement.

Timestamp verification (pre-reg commit hash strictly before first cell write) is out of scope for
this module — it requires shelling to git and a live commit; the confirmatory runner does that at
its own boundary. This module owns the file+arms+comparator half.

`arms_fingerprint` shares `fingerprint`'s sha256(canonical-json)[:12] pipeline, which
`research/scripts/bench_coding.py` and `research/scripts/assay_swebench_confirmatory.py` import:
one authoritative helper so pre-reg validation and cell-provenance hash the same way.
"""
```

   New:

```python
"""Refuses a confirmatory run unless its pre-registration file, arms and comparator match."""
```

   Line 4 (blank, formerly line 32) and line 5 (`from __future__ import annotations`) follow. The file is then 170 lines.

2. In `scripts/gen_topology_records.py`, replace lines 3–13.

   Old:

```python
"""Generate the committed CI-mode run records of the examples and the patterns that ship one.

SINGLE SOURCE: each record is generated from its CI configuration, the same zero-argument
factory its tests and `substrate run --topology-module` use, and is written beside its code:
`examples/ci_configurations.py` for the examples, `agents/patterns/code_review/ci_configuration.py`
for the code_review pattern, `research/swebench/solver/ci_configuration.py` for swebench_repair.

Regenerate with `uv run python scripts/gen_topology_records.py`. The wall-clock `t` varies per
generation (excluded from D-8 log-equivalence); the event SEQUENCE and the decision hashes are
stable (the tests assert those, not `t`).
"""
```

   New:

```python
"""Regenerates the committed CI-mode run record of each example and pattern that ships one."""
```

   Line 4 stays blank and line 5 is then `from __future__ import annotations`. The file is then 46 lines.

### Content assertions

- `test "$(sed -n 3p research/assay/preregistration.py)" = '"""Refuses a confirmatory run unless its pre-registration file, arms and comparator match."""'` returns 0.
- `test "$(sed -n 5p research/assay/preregistration.py)" = 'from __future__ import annotations'` returns 0.
- `test "$(sed -n 3p scripts/gen_topology_records.py)" = '"""Regenerates the committed CI-mode run record of each example and pattern that ships one."""'` returns 0.
- `test "$(sed -n 5p scripts/gen_topology_records.py)" = 'from __future__ import annotations'` returns 0.
- `test "$(wc -l < research/assay/preregistration.py | tr -d ' ')" = 170 && test "$(wc -l < scripts/gen_topology_records.py | tr -d ' ')" = 46` returns 0.
- `sh -c "! grep -qE 'round-3|D-8' research/assay/preregistration.py scripts/gen_topology_records.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/assay/preregistration.py scripts/gen_topology_records.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay/preregistration.py scripts/gen_topology_records.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile scripts/gen_topology_records.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_preregistration.py tests/examples/test_examples_through_the_command_line.py research/tests/swebench/solver/test_bundled_swebench_repair.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: neither file is under `src/substrate`. No test imports `gen_topology_records.py`; two of the tests name it in a failure message, so `py_compile` is its check, and the script is not run (it rewrites the committed records).

## observation contract

- The pytest command passes as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file's docstring is the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-9 and G4-10. The gap-B search of `DECK-chunk-1.md` asked for a number directly after "round" and for "decision #N"; "round-3" and "D-8" escaped it.
- Old paragraphs go (chunk 1 Settled 9). `assay/cells.py:79-105` no longer holds `provenance_status`, which lives in `src/substrate/evaluation/assay_format.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
