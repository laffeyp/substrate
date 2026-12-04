# Sprint 515 — move `conversation.py` and `instruments/` into `topologies/_shared/` (stage 12, Contents of topologies/, 2 of 5)

```yaml
---
id: 515
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization, Contents of topologies/)
pass_kind: architecture
depends_on: [514]
plan: SEQUENCE :247; design r4 §"Contents of `topologies/`" (`conversation.py` → `topologies/_shared/`; `instruments/` → `topologies/_shared/`); hard-rule-6 exception logged — two moves one concept ("shared conversation engine and its side Producers move out of the topologies/ top level")
cross_repo: substrate only (grep over `../substrate-ui/` returns no references to `substrate.topologies.conversation` or `substrate.topologies.instruments`)
hard_rule_6_exception: YES — two file-group moves in one card. The design r4 §"Contents of topologies/" names conversation.py and instruments/ as a pair ("shared engine" + "Producers shared by conversation topologies"); separating them would leave the package half-created. Logged per card 495/500/512/513 precedent.
---
```

## Context the builder reads first

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. `process/WORKING_AGREEMENT.md`.

## Scope

**Create** `src/substrate/topologies/_shared/__init__.py` with SPDX header and the standard one-line module docstring stating "Shared engine (`conversation`) and shared side Producers (`instruments`) used by the conversation-family topologies (natural_conversation, debate, prisoners_dilemma, intel_asymmetry)."

**Move (`git mv`):**
- `src/substrate/topologies/conversation.py` → `src/substrate/topologies/_shared/conversation.py`.
- `src/substrate/topologies/instruments/` → `src/substrate/topologies/_shared/instruments/` (the whole directory with its `__init__.py`, `common_ground.py`, `grader.py`, `repair.py`, `scoring.py`).

**Convert the moved files' own imports** — the only intra-package references in `conversation.py` are to `instruments/` and they stay `from .instruments.repair import ...` after the move (both now under `_shared/`). The `instruments/*.py` files do not import from `conversation`. Read every moved file IN FULL and repoint any `from ..foo` whose relative depth changed by the folder relocation.

**Repoint importers** (from the live grep):

- `src/substrate/topologies/natural_conversation/__init__.py:20` — `from ..conversation import (...)` → `from .._shared.conversation import (...)`.
- `src/substrate/topologies/natural_conversation/__init__.py:28-30` — `from ..instruments.X import Y` → `from .._shared.instruments.X import Y` (three lines).
- `src/substrate/topologies/debate/__init__.py:15` — `from ..conversation import ...` → `from .._shared.conversation import ...`.
- `src/substrate/topologies/prisoners_dilemma/__init__.py:21` — same pattern.
- `src/substrate/topologies/intel_asymmetry/__init__.py:20` — same pattern.
- `tests/test_conversation_topology.py:14` — `from substrate.topologies.conversation import ...` → `from substrate.topologies._shared.conversation import ...`.
- `tests/test_instruments_grader.py:12` — `from substrate.topologies.conversation import ...` → `from substrate.topologies._shared.conversation import ...`.
- `tests/test_instruments_grader.py:13,14` — `from substrate.topologies.instruments.X import Y` → `from substrate.topologies._shared.instruments.X import Y`.
- `tests/test_instruments_scoring.py:7` — `from substrate.topologies.instruments.scoring import (...)` → `from substrate.topologies._shared.instruments.scoring import (...)`.

**Run a live grep yourself** before you finish: `grep -rnE 'from \.\.?conversation|from \.\.?instruments|from substrate\.topologies\.(conversation|instruments)' src/ tests/ scripts/`. If the grep returns any site the list above misses, repoint it and record it in your report.

**DO NOT TOUCH:**
- The content of any moved file (functions, docstrings, `__all__`).
- The layers contract in `pyproject.toml` — `_shared` sits inside `substrate.topologies`, the existing contract still applies.
- `tests/substrate_ui_boundary_names.py` — no boundary entry references `substrate.topologies.conversation` or `substrate.topologies.instruments` (confirmed by grep).

## Invariant

After your changes:
- `test -d src/substrate/topologies/_shared && test -f src/substrate/topologies/_shared/__init__.py && test -f src/substrate/topologies/_shared/conversation.py && test -d src/substrate/topologies/_shared/instruments`.
- `test ! -e src/substrate/topologies/conversation.py && test ! -e src/substrate/topologies/instruments`.
- `grep -rnE 'from \.\.?conversation|from substrate\.topologies\.conversation|from \.\.?instruments|from substrate\.topologies\.instruments' src/ tests/ scripts/` returns nothing (all references now reach `_shared`).
- `lint-imports` passes with `Contracts: 3 kept, 0 broken.`.
- Every record on disk byte-identical.

## Command exit codes (all must be 0)

From the substrate worktree root with `PYTHONPATH="$PWD/src"` set on every Python command:

- `python -m pytest tests/test_conversation_topology.py tests/test_instruments_grader.py tests/test_instruments_scoring.py tests/test_golden_master_18_360.py -q`.
- `python -m pytest -m "not realmodel" -q`.
- `substrate conformance --no-perf`.
- `python -m mypy`.
- `lint-imports`.
- `ruff check .` and `ruff format --check .`.

## Done

`conversation.py` and `instruments/` live under `topologies/_shared/`; nothing outside the package references the old paths; all gates green.

## Notes

- Pure relocation. No behaviour change. Golden master byte-identical.
- When Python cannot find the package after the moves because the main venv's editable install points at the main checkout, set `PYTHONPATH="$PWD/src"` — the previous sprint's cards used this and it works.
- The builder COMMITS and the SUPERVISOR grades + pushes. Commit exactly once with message `topologies: move conversation.py and instruments/ into topologies/_shared/ (sprint 515, Contents of topologies/)`. No attribution footer. Do NOT push.
- Report the commit SHA, the four invariant checks (file layout, grep, lint-imports, gate tally), and any file you repointed that the Scope list missed. A `idle_notification` from you is a HARD return — finish all checks and commit before yielding.

## Supervisor report shape

One paragraph: commit SHA; the grep that confirms the old paths are gone; the pass/fail tally from every gate; any file not listed above that you touched, with its reason.
