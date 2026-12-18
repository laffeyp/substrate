# Sprint 370 — one-sentence docstrings for `assay/cells.py` and `assay/preregistration.py`

```yaml
---
id: 370
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/assay/cells.py` and `research/assay/preregistration.py` with one plain sentence each. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/assay/cells.py`
- `research/assay/preregistration.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the module docstring changes in each file; every import, name and statement stays.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/cells.py`
- `research/assay/preregistration.py`

### Change 1: `research/assay/cells.py`, lines 3–10

Old:

```python
"""A cells JSONL (+ its `.meta.json`) -> an assay Report — the canonical "read a finished assay run"
seam, so the CLI (`research/scripts/bench_coding.py report`) and the substrate-ui server share ONE
implementation and the arm matrix can't drift between them.

Reconstructs CaseResults from the incrementally-written rows (null compute -> 0; a salvage/fail cell
legitimately made no calls) and the Suite from the meta sidecar + the pre-registered coding bank,
then runs the same `build_report`. Coding-assay-specific for now (it knows the coding bank); other
assay types reconstruct their own suite when they exist."""
```

New:

```python
"""Rebuilds a finished run's assay report from its cells file and sidecar files."""
```

### Change 2: `research/assay/preregistration.py`, lines 3–31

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
"""Checks a pre-registration file's fields and refuses a run whose arms differ from it."""
```

### Content assertions

- `grep -Fxq "\"\"\"Rebuilds a finished run's assay report from its cells file and sidecar files.\"\"\"" research/assay/cells.py`
- `grep -Fxq "\"\"\"Checks a pre-registration file's fields and refuses a run whose arms differ from it.\"\"\"" research/assay/preregistration.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/assay/cells.py research/assay/preregistration.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay/cells.py research/assay/preregistration.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/assay/cells.py research/assay/preregistration.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_cells.py research/tests/assay/test_assay_preregistration.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the one sentence above, and every command returns 0.

## notes

`preregistration.py` fails ruff `D400` today; the new sentence passes it. Its old text also places `provenance_status` in `assay/cells.py`; the function is in `substrate.evaluation.assay_format`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
