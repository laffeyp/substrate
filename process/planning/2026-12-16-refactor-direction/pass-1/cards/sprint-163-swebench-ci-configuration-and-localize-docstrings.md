# Sprint 163 — the SWE-bench CI factory and the localizer open with one plain sentence

```yaml
---
id: 163
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes `research/swebench/solver/ci_configuration.py` or `research/swebench/solver/localize.py`.

## scope

Replace the module docstrings of `research/swebench/solver/ci_configuration.py` (which cites sprint 188 and names `examples/ci_configurations.py`, a path that does not exist as written) and `research/swebench/solver/localize.py` (which cites "§5" and "#24") with one plain sentence each, saying what the file does. The property to check: each file's module docstring is one line, equal to the sentence below, and the tests that import the two modules pass.

## prerequisites

- none
- Deck order: after 162.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/swebench/solver/ci_configuration.py` (69 lines)
- `research/swebench/solver/localize.py` (86 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; no line of code changes. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solver/ci_configuration.py`
- `research/swebench/solver/localize.py`

### Steps

1. In `research/swebench/solver/ci_configuration.py`, replace lines 3–14.

   Old:

```python
"""CI-mode factory for `swebench_repair_topology` — Sprint 188 (roadmap v2 S2 part 2 of 2).

Like `examples/ci_configurations.py`, a zero-arg factory constructs a fully-configured topology
with deterministic responders, so it runs with no network and produces a byte-stable record.
`swebench_repair` requires a git checkout on disk (the SEARCH/REPLACE applier clones the base and
applies edits); the factory below creates a fixture repo at a deterministic path so the recorded run
is stable across regenerations.

The fixture path defaults to `~/.substrate/ci-fixtures/swebench_repair/`. Override with
`SUBSTRATE_CI_FIXTURE_ROOT`. The factory writes the fixture idempotently: first call
initializes the repo, subsequent calls reuse it. `git init` runs once; `git commit` runs once.
"""
```

   New:

```python
"""A zero-argument factory for the SWE-bench repair topology on a local fixture repository."""
```

   The file is then 58 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/swebench/solver/localize.py`, replace lines 3–11.

   Old:

```python
"""LOCALIZE — the swebench solver's localization phase.

v1: LLM-on-repo-skeleton for file-level localization — the embedding arm is a deliberate cut, GATED
on a measured `recall_at_k` (design §5); without recall measured, a low resolve rate can't be
attributed to localization vs repair. Emits SuspectFiles (the model's suspect set from the issue +
repo skeleton) and EditLocations (the targets the Repairer edits). `recall_at_k(suspect, gold)` is
the observable (#24), computed against the gold-patch files (the ground truth we have at eval time,
NOT shown to the solver).
"""
```

   New:

```python
"""The localization Producer that asks a model for suspect files, and recall measures over them."""
```

   The file is then 78 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/swebench/solver/ci_configuration.py` prints `"""A zero-argument factory for the SWE-bench repair topology on a local fixture repository."""`.
- `sed -n 3p research/swebench/solver/localize.py` prints `"""The localization Producer that asks a model for suspect files, and recall measures over them."""`.
- `test "$(wc -l < research/swebench/solver/ci_configuration.py)" -eq 58 && test "$(wc -l < research/swebench/solver/localize.py)" -eq 78` returns 0.
- `sh -c "! grep -qiE 'sprint|§|#24|examples/ci_configurations' research/swebench/solver/ci_configuration.py research/swebench/solver/localize.py"` returns 0.
- `head -1 research/swebench/solver/ci_configuration.py research/swebench/solver/localize.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/solver/ci_configuration.py research/swebench/solver/localize.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/solver/ci_configuration.py research/swebench/solver/localize.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/solver/test_bundled_swebench_repair.py research/tests/swebench/solver/test_swebench_repair_declared_384.py research/tests/swebench/solver/test_swebench_localize.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `9 passed`, as at `76feb96b`. The first two files import `research.swebench.solver.ci_configuration`; `test_swebench_localize.py` imports `research.swebench.solver.localize`. If card 169 has run before this one, the count is the same: 169 changes only the docstring of `test_swebench_localize.py`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Gap B of the review, entries 19 and 20 of the list in `DECK-chunk-1.md`. The sentence says what the file does when pass 1 ends (deck Settled 9); the sprint, section and observable citations go.
- The fixture root and its override stay stated in `_fixture_root` (`SUBSTRATE_CI_FIXTURE_ROOT`, else `substrate_home() / "ci-fixtures" / "swebench_repair"`).
- `W505` holds docstrings to 100 columns; the new lines are 94 and 99 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
