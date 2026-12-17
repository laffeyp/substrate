# Sprint 158 — the two smoke scripts open with one plain sentence

```yaml
---
id: 158
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes `research/scripts/smoke_container_arm_n5.py` or `research/scripts/smoke_shim_under_load.py`.

## scope

Replace the module docstrings of `research/scripts/smoke_container_arm_n5.py` (which cites sprints 179 and 180, round 2, "§ 2", and names `process/smokes`, a folder that does not exist) and `research/scripts/smoke_shim_under_load.py` (which cites sprints 168, 170 and 179, round 2, and names `process/smokes`) with one plain sentence each, saying what the script does. The property to check: each file's module docstring is one line, equal to the sentence below, and both files still compile.

## prerequisites

- none
- Deck order: after 157.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/scripts/smoke_container_arm_n5.py` (181 lines)
- `research/scripts/smoke_shim_under_load.py` (233 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment (the word "NOTE:" on line 18 of `smoke_shim_under_load.py` is docstring prose, not one of the Architect's `# NOTE:` comments, and goes with the docstring).
- Only the docstring lines below change; no code, string or default changes, `process/smokes/` in the `OUT_DIR` defaults (lines 61 and 69) and the three printed messages of `smoke_shim_under_load.py` that name "Sprint 168" (lines 214, 222 and 223) included; those are output strings, not the docstring, and the content assertion below asks only for the sprint numbers the docstring cites (170, 179, 180). No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/smoke_container_arm_n5.py`
- `research/scripts/smoke_shim_under_load.py`

### Steps

1. In `research/scripts/smoke_container_arm_n5.py`, replace lines 3–40, the module docstring, from the opening line

```python
"""Behavioral smoke: `container_arm` against 5 Lite instances, read the record.
```

   to the closing `"""` on its own line at line 40 (the line before it is `    uv run python research/scripts/smoke_container_arm_n5.py`), with this one line:

```python
"""Runs the container arm on a few SWE-bench Lite instances and prints what their records show."""
```

   The file is then 144 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/scripts/smoke_shim_under_load.py`, replace lines 3–48, the module docstring, from the opening line

```python
"""Behavioral smoke: fire the light topology + fixed rate-limit wrapper + real Ollama on 3-10 Lite
```

   to the closing `"""` on its own line at line 48 (the line before it is `    OLLAMA_HOST + OLLAMA_API_KEY: Cloud endpoint credentials`), with this one line:

```python
"""Runs the solver arm on a few SWE-bench Lite instances and counts verdicts and rate limits."""
```

   The file is then 188 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/scripts/smoke_container_arm_n5.py` prints `"""Runs the container arm on a few SWE-bench Lite instances and prints what their records show."""`.
- `sed -n 3p research/scripts/smoke_shim_under_load.py` prints `"""Runs the solver arm on a few SWE-bench Lite instances and counts verdicts and rate limits."""`.
- `test "$(wc -l < research/scripts/smoke_container_arm_n5.py)" -eq 144 && test "$(wc -l < research/scripts/smoke_shim_under_load.py)" -eq 188` returns 0.
- `sh -c "! grep -qiE 'sprint 1(70|79|80)|round-2|§' research/scripts/smoke_container_arm_n5.py research/scripts/smoke_shim_under_load.py"` returns 0.
- `head -1 research/scripts/smoke_container_arm_n5.py research/scripts/smoke_shim_under_load.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/smoke_container_arm_n5.py research/scripts/smoke_shim_under_load.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/smoke_container_arm_n5.py research/scripts/smoke_shim_under_load.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/smoke_container_arm_n5.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/smoke_shim_under_load.py`

No pytest command: no test imports or reads either script (`grep -rlE 'smoke_container_arm|smoke_shim' --include='*.py' tests research/tests` prints nothing at `76feb96b`). Running either script needs Docker and a live Ollama endpoint, so `py_compile` is the check that the file still parses. No `mypy` command: `mypy` checks `src/substrate` only.

## observation contract

- Both `py_compile` commands exit 0 and print nothing.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both scripts open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Gap B of the review, entries 9 and 10 of the list in `DECK-chunk-1.md` (counted from `research/assay/__init__.py`, the card-137 entry left out). The sentence says what the script does when pass 1 ends (deck Settled 9); the sprint and review citations, the paper argument and the usage and environment blocks go.
- The environment variables each script reads stay named in its code: `smoke_container_arm_n5.py` lines 58–61 (`SUBSTRATE_ARM_N`, `SUBSTRATE_ARM_MODEL`, `SUBSTRATE_OLLAMA_TIER`, `SUBSTRATE_ARM_OUT`), `smoke_shim_under_load.py` lines 66–69 (`SUBSTRATE_SMOKE_N`, `SUBSTRATE_SMOKE_MODEL`, `SUBSTRATE_OLLAMA_TIER`, `SUBSTRATE_SMOKE_OUT`).
- "The container arm" is the arm named `tool_loop_container` in the cells the script reads (line 116); "the solver arm" is `SWEBENCH_ARMS=solver` (line 125).
- `W505` holds docstrings to 100 columns; both new lines are within it (98 and 96 columns).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
