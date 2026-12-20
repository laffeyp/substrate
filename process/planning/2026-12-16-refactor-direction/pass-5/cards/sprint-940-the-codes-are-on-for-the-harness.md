---
id: 940
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 940 — the codes of the standard are on for the harness

*Committed in substrate-ui. It runs last of the group `harness`.*

## scope

`ruff.toml` sets no code aside for `harness/**` but `INP001`, which does not apply to a folder that is no package. A new finding of `PLC0415` or `ANN401` in the harness's Python fails the commit hook.

## prerequisites

- 900 (puts the codes on and sets these two aside)
- 903–907 (bring `harness/observation/` to the codes)
- 938, 939 (the Python of `harness/shakeout/`)
- 920 (runs before this card, which is the last of the group)

## context_files

- `../standards/python-form.md`, "Tooling"
- `../sdd-kit-3/AGENTS.md`
- `ruff.toml`, as card 900 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No Python file changes. Every code that was on stays on.
- The line of `harness/fixtures/code/**` stays: the gates compare the bytes of those two modules.

## artifact contract

### Files created

- none

### Files modified

- `ruff.toml`

### Edits

In `[lint.per-file-ignores]`. Old:

```toml
"scripts/**" = ["INP001"]
# Findings that are still there, until the cards of the harness mend them: PLC0415 and ANN401.
"harness/**" = ["INP001", "PLC0415", "ANN401"]
```

New:

```toml
"scripts/**" = ["INP001"]
"harness/**" = ["INP001"]
```

### Content assertions

- The two codes are on for the harness, and off for the frozen files alone:

```
uv run --project . python -c '
import subprocess, sys
text = "\"\"\"Says.\"\"\"\n\nfrom typing import Any\n\n\ndef read(value: Any) -> None:\n    import os\n\n    os.getcwd()\n"
def found(name):
    run = subprocess.run([sys.executable, "-m", "ruff", "check", "--output-format", "concise", "--stdin-filename", name, "-"], input=text, capture_output=True, text=True)
    return {code for code in ("INP001", "ANN401", "PLC0415") if code in run.stdout}
assert found("harness/observation/probe.py") == {"ANN401", "PLC0415"}
assert found("harness/shakeout/fixtures/probe.py") == {"ANN401", "PLC0415"}
assert found("harness/fixtures/code/probe.py") == set()
'
```

- `sh -c 'test "$(grep -c "^\"harness/" ruff.toml)" -eq 2'`

### Command exit codes

Each returns 0:

- `uv run --project . ruff check .`
- `uv run --project . ruff format --check .`
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 harness/observation harness/shakeout`
- `npm run typecheck`
- `uv run --project . python scripts/checks/check_gate_index.py`
- `uvx pre-commit@4.7.0 run ruff-check --all-files`

## observation contract

None; the card changes no behavior. The commit hook and CI run `ruff check`, so both hold the two codes from this commit on.

## rules

- The standard's "Tooling": a code off for a folder is named there, and the card that finishes the folder's last file takes it out.

## done criteria

No code of the standard is set aside for the harness's own Python.

## notes

Where `ruff check .` names a file of `harness/`, a card before this one left a finding. The builder stops there, as checklist E4 says, and adds no ignore.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
