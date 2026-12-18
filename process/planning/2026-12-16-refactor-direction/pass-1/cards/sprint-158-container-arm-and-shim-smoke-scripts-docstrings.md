# Sprint 158 — the two smoke scripts open with one plain sentence

```yaml
---
id: 158
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `efc85d8b`. No card before this one changes `research/scripts/smoke_container_arm_n5.py` or `research/scripts/smoke_shim_under_load.py`.

## scope

Replace the module docstring of `research/scripts/smoke_container_arm_n5.py` (lines 3–40; it cites sprint 180, round-2 R1, sprint 179 and the paper's "§ 2") and the module docstring of `research/scripts/smoke_shim_under_load.py` (lines 3–48; it cites sprints 179, 168 and 170, round-2 M5 and roadmap v2 S5.2, and names `process/smokes/`, a folder that does not exist) with one plain sentence each, saying what the script does. The property to check: line 3 of each file is the one-line docstring given below, and both files still compile.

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

- `research/scripts/smoke_container_arm_n5.py`
- `research/scripts/smoke_shim_under_load.py`

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2 of each file, the SPDX and copyright header, do not change. Neither file has a `# NOTE:` comment; the word "NOTE:" on line 18 of `smoke_shim_under_load.py` is prose inside the docstring and goes with it.
- No code line changes. The `process/smokes/` defaults of `OUT_DIR` (line 61 of `smoke_container_arm_n5.py`, line 69 of `smoke_shim_under_load.py`) and the printed strings naming "Sprint 168" (lines 214, 222 and 223 of `smoke_shim_under_load.py`) are program output, not docstring, and stay.
- No file other than the two below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/smoke_container_arm_n5.py`
- `research/scripts/smoke_shim_under_load.py`

### Steps

1. In `research/scripts/smoke_container_arm_n5.py`, replace lines 3–40. Old, line 3:

```python
"""Behavioral smoke: `container_arm` against 5 Lite instances, read the record.
```

   through line 40, a lone `"""`, whose preceding line 39 is:

```python
    uv run python research/scripts/smoke_container_arm_n5.py
```

   New, one line:

```python
"""Runs the container arm on a few SWE-bench Lite instances and prints what their records show."""
```

   Line 41 (blank) and line 42 (`from __future__ import annotations`) follow unchanged. The file is then 144 lines.

2. In `research/scripts/smoke_shim_under_load.py`, replace lines 3–48. Old, lines 3–4:

```python
"""Behavioral smoke: fire the light topology + fixed rate-limit wrapper + real Ollama on 3-10 Lite
instances.
```

   through line 48, a lone `"""`, whose preceding line 47 is:

```python
    OLLAMA_HOST + OLLAMA_API_KEY: Cloud endpoint credentials
```

   New, one line:

```python
"""Runs the solver arm on a few SWE-bench Lite instances and counts verdicts and rate limits."""
```

   Line 49 (blank) and line 50 (`from __future__ import annotations`) follow unchanged. The file is then 188 lines.

### Content assertions

- `sed -n 3p research/scripts/smoke_container_arm_n5.py` prints `"""Runs the container arm on a few SWE-bench Lite instances and prints what their records show."""`.
- `sed -n 3p research/scripts/smoke_shim_under_load.py` prints `"""Runs the solver arm on a few SWE-bench Lite instances and counts verdicts and rate limits."""`.
- `test "$(wc -l < research/scripts/smoke_container_arm_n5.py)" -eq 144 && test "$(wc -l < research/scripts/smoke_shim_under_load.py)" -eq 188` returns 0.
- `sed -n 5p research/scripts/smoke_container_arm_n5.py | grep -qx 'from __future__ import annotations' && sed -n 5p research/scripts/smoke_shim_under_load.py | grep -qx 'from __future__ import annotations'` returns 0.
- `sh -c "! grep -qiE 'sprint 1(70|79|80)|round-2|§' research/scripts/smoke_container_arm_n5.py research/scripts/smoke_shim_under_load.py"` returns 0.
- `head -1 research/scripts/smoke_container_arm_n5.py research/scripts/smoke_shim_under_load.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/smoke_container_arm_n5.py research/scripts/smoke_shim_under_load.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/smoke_container_arm_n5.py research/scripts/smoke_shim_under_load.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/smoke_container_arm_n5.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/smoke_shim_under_load.py`

No pytest command: `git grep -lE 'smoke_container_arm|smoke_shim' efc85d8b -- tests research/tests` prints nothing, so no test reads either script, and running either needs Docker and a live Ollama endpoint. `py_compile` is the check that each file still parses. No `mypy` command: `mypy` checks `src/substrate` only.

## observation contract

- Both `py_compile` commands exit 0 and print nothing.
- No run record changes by design. The full suite and the project-wide gates run once at the pass close (checklist G), not by this card (direction 25).

## done criteria

Both smoke scripts open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Gap B of the review, entries 9 and 10 of the list in `DECK-chunk-1.md`. The sentence says what the script does when pass 1 ends (deck Settled 9); the sprint and review citations, the paper argument, and the Usage and Env blocks go.
- The environment variables stay named in the code: `smoke_container_arm_n5.py` lines 58–61 (`SUBSTRATE_ARM_N`, `SUBSTRATE_ARM_MODEL`, `SUBSTRATE_OLLAMA_TIER`, `SUBSTRATE_ARM_OUT`); `smoke_shim_under_load.py` lines 66–69 (`SUBSTRATE_SMOKE_N`, `SUBSTRATE_SMOKE_MODEL`, `SUBSTRATE_OLLAMA_TIER`, `SUBSTRATE_SMOKE_OUT`).
- "The container arm" is the arm the script filters on, `tool_loop_container` (line 116 of `smoke_container_arm_n5.py`); "the solver arm" is `SWEBENCH_ARMS=solver` (line 125 of `smoke_shim_under_load.py`). Both default to 5 instances (`"5"` on lines 58 and 66).
- `W505` holds docstrings to 100 columns; the new lines are 98 and 96 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
