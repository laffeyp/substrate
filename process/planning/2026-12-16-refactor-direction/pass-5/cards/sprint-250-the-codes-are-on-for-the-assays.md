---
id: 250
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 250 — the codes are on for the assays

## scope

`pyproject.toml` sets no code of the standard aside for `research/assay/`, `research/scripts/` and their tests but `INP001`, which does not apply to them. What `research/swebench/` still breaks is set aside for it alone, until card 289.

## prerequisites

- 221–226, 1146–1148, 228–237, 1152–1154, 239–249 (bring the files to the codes)
- 179 (the last card before these that changes `pyproject.toml`)

## context_files

- `../standards/python-form.md`, "Tooling"
- `../sdd-kit-3/AGENTS.md`
- `pyproject.toml`, `[tool.ruff.lint.per-file-ignores]`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The lines of the other trees do not change.
- Each code set aside for `research/swebench/` and its tests is one that ruff finds there today.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Edits

**`pyproject.toml`**. Old:

```toml
"research/**" = [
  "S101", "INP001", "PLC0415", "N818", "N802", "N806", "PLW0603", "ASYNC230", "PT011",
  "ANN401", "SLF001", "FBT001",
]
"research/tests/**" = ["S108"]
"research/scripts/**" = ["S108", "S310", "S311"]
```

New:

```toml
"research/**" = ["INP001"]
"research/tests/**" = ["S101", "S108"]
"research/swebench/**" = ["S101", "PLC0415", "N818", "N806", "ANN401", "FBT001"]
"research/tests/swebench/**" = ["PLC0415", "N802", "PT011", "SLF001"]
# BENCH_SCRATCH is /tmp unless the environment says otherwise, as the script's usage tells.
"research/scripts/bench_coding.py" = ["S108"]
# A simulation is seeded so that it can be repeated; it keeps no secret.
"research/scripts/power_sim.py" = ["S311"]
```

### Content assertions

- `sh -c 'test "$(grep -cE "^\"research/" pyproject.toml)" -eq 6'`
- Each of the two files breaks the code its ignore names, and no other file of the two folders does:

```
sh -c 'uv run --locked --extra dev --python 3.12 ruff check --isolated --select S108,S311 --output-format concise research/scripts research/assay | grep -E "S108|S311" | grep -vE "bench_coding\.py.* S108 |power_sim\.py.* S311 " | wc -l | grep -qx " *0"'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/assay research/scripts research/tests/assay research/tests/scripts` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` returns 0
- `uv lock --check` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" research/tests/assay research/tests/scripts tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior. Its last command runs every test of the group once.

## rules

- "Tooling" of the standard: `INP001` does not apply to research folders, which are not packages. A code that is off for a lasting reason names the file and the reason.

## done criteria

No ignore by tree is left for the files of the assays.

## notes

`S101`, `S108`, `S310` and `S311` are no codes of the standard. The tests assert, so `S101` stays for them. No script opens a URL by `urllib`, so `S310` goes.

Card 289 takes out the two lines for `research/swebench/`, and quotes them as this card leaves them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
