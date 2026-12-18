# Sprint 159 — the solve-instance and wire-check scripts open with one plain sentence

```yaml
---
id: 159
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes `research/scripts/solve_instance.py` or `research/scripts/summarize_wire_check.py`.

## scope

Replace the module docstrings of `research/scripts/solve_instance.py` (which cites sprint 451 and review marks "#69" and "#61") and `research/scripts/summarize_wire_check.py` (which cites "S9", the roadmap's `§ "Sprint 9"`, and names `summarize_wire_check_boundaries.py`, a script that does not exist) with one plain sentence each, saying what the script does. The property to check: each file's module docstring is one line, equal to the sentence below, and both files still compile.

## prerequisites

- none
- Deck order: after 158.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/scripts/solve_instance.py` (143 lines)
- `research/scripts/summarize_wire_check.py` (125 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; no code or string changes, the usage message of `summarize_wire_check.py` (line 44 before the card) included. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/solve_instance.py`
- `research/scripts/summarize_wire_check.py`

### Steps

1. In `research/scripts/solve_instance.py`, replace lines 3–15.

   Old:

```python
"""EXPLORATORY real-MODEL solve of ONE SWE-bench instance through `swebench_repair_topology` (review
#69 NET: keep the first real-model solve EXPLORATORY — a single instance, NOT a reported
resolve-rate; the power gates + the exclude-disclosure gate the RATE, not this).

A real Ollama coder model localizes + drafts SEARCH/REPLACE edits; the topology emits the first
patch that applied; the swebench Docker oracle grades it. There is no in-topology test selection
(retired, sprint 451; the harness grades). Banks recall@k (did localization even contain the gold
files — a localization miss is attributable, #61). Real, slow, env-gated (Docker + the cached
image + a live Ollama). Run on the Architect's box, never CI.

Usage: uv run python research/scripts/solve_instance.py [instance_id] [model]
       (defaults: pallets__flask-4045, qwen2.5-coder:7b)
"""
```

   New:

```python
"""Solves one SWE-bench instance with a real Ollama model and grades the chosen patch in Docker."""
```

   The file is then 131 lines; the blank line and `import asyncio` follow unchanged.

2. In `research/scripts/summarize_wire_check.py`, replace lines 3–23.

   Old:

```python
"""Summarize a wire-check cells JSONL against the S9 observation contract.

Usage:
    uv run python research/scripts/summarize_wire_check.py <cells.jsonl>

Reads the cells JSONL a confirmatory-runner sweep wrote and reports the four numeric
checks the roadmap v2 § "Sprint 9" observation contract names:

    1. Total cells present / expected (N=300 for Lite, N=500 for Verified).
    2. Verdict distribution: pass / fail / no_verdict; reason_counts across no_verdict rows.
    3. Source distribution: run / salvage / error.
    4. Per-repo cell count + wall-clock spread (the interleaving check — no repo should
       dominate a batch).
    5. Elapsed statistics: min / p50 / p95 / max per-cell wall (seconds).
    6. Model-call statistics: min / p50 / p95 / max per-cell prompt+completion tokens.

The observation contract's boundary-event checks (`RateLimitDenied` count per cell,
`ContainerKilled` count = 0, sustained rate-limit bound) require reading the per-cell
records, not the cells JSONL alone; a follow-on script `summarize_wire_check_boundaries.py`
will read the records for those. The cells file is the fast summary.
"""
```

   New:

```python
"""Prints counts and spreads of verdicts, sources, repos, wall time and tokens from a cells file."""
```

   The file is then 105 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/scripts/solve_instance.py` prints `"""Solves one SWE-bench instance with a real Ollama model and grades the chosen patch in Docker."""`.
- `sed -n 3p research/scripts/summarize_wire_check.py` prints `"""Prints counts and spreads of verdicts, sources, repos, wall time and tokens from a cells file."""`.
- `test "$(wc -l < research/scripts/solve_instance.py)" -eq 131 && test "$(wc -l < research/scripts/summarize_wire_check.py)" -eq 105` returns 0.
- `sh -c "! grep -qiE 'sprint|§|#69|#61|_boundaries' research/scripts/solve_instance.py research/scripts/summarize_wire_check.py"` returns 0.
- `head -1 research/scripts/solve_instance.py research/scripts/summarize_wire_check.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/solve_instance.py research/scripts/summarize_wire_check.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/solve_instance.py research/scripts/summarize_wire_check.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/solve_instance.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/summarize_wire_check.py`

No pytest command: no test imports or reads either script (`grep -rlE 'solve_instance|summarize_wire_check' --include='*.py' tests research/tests` prints nothing at `76feb96b`). `solve_instance.py` needs Docker, git and a live Ollama model to run, so `py_compile` is the check that each file still parses. No `mypy` command: `mypy` checks `src/substrate` only.

## observation contract

- Both `py_compile` commands exit 0 and print nothing.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both scripts open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Gap B of the review, entries 11 and 12 of the list in `DECK-chunk-1.md`. The sentence says what the script does when pass 1 ends (deck Settled 9); the sprint, review and roadmap citations and the usage blocks go.
- The arguments stay stated in code: `solve_instance.py` lines 37–38 (instance id, default `pallets__flask-4045`; model, default `qwen2.5-coder:7b`), `summarize_wire_check.py` its usage message `usage: summarize_wire_check.py <cells.jsonl>`.
- `research/swebench/suite.py:8` names `research/scripts/solve_instance.py`; that file is not changed.
- `W505` holds docstrings to 100 columns; the new lines are 99 and 100 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
