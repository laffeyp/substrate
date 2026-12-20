---
id: 349
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 349 — the codes are on for the tests of the record and the runtime

## scope

`pyproject.toml` sets no code of the standard aside for `tests/record/` and `tests/runtime/`, but for `INP001`, which does not apply to tests.

## prerequisites

- 331 to 348 and 1151 (mend the last findings of the two folders)
- 324 (narrows `"tests/**"`, and gives the two folders entries of their own)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `pyproject.toml`, as card 324 leaves it
- `process/planning/2026-12-16-refactor-direction/pass-5/DECK-substrate-tests-and-scripts-b.md`, "The settings, and writer a"

## signal contract

### Emits

- none; a setting only

### Consumes

- the files under `context_files`

### Invariants

- The codes of every other folder stay as they are.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Edits

In the table `[tool.ruff.lint.per-file-ignores]`, the two entries that card 324 adds go, each whole, however its list is broken into lines:

```toml
"tests/record/**" = ["S110", "BLE001", "PLC0415", "N818", "N801", "N802", "N806", "RUF012", "PT011", "ANN401", "SLF001", "FBT001"]
"tests/runtime/**" = ["S110", "BLE001", "PLC0415", "N818", "N801", "N802", "N806", "RUF012", "PT011", "ANN401", "SLF001", "FBT001"]
```

### Content assertions

- `sh -c '! grep -nE "^\"tests/(record|runtime)" pyproject.toml'`
- `sh -c 'printf "\"\"\"A probe.\"\"\"\n\n\ndef f(x: bool) -> None:\n    import os\n\n    assert os\n" | uv run --locked --extra dev --python 3.12 ruff check --select PLC0415,FBT001 --stdin-filename tests/record/probe.py - ; test $? = 1'`
- `sh -c 'printf "\"\"\"A probe.\"\"\"\n\n\ndef f(x: bool) -> None:\n    import os\n\n    assert os\n" | uv run --locked --extra dev --python 3.12 ruff check --select PLC0415,FBT001 --stdin-filename tests/runtime/probe.py - ; test $? = 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/record tests/runtime` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record tests/runtime tests/test_structure.py` returns 0

## observation contract

None; the card changes a setting.

## rules

- the standard's "Tooling": the step that rewrites the places a code breaks turns it on, and `INP001` does not apply to tests.

## done criteria

A new finding in either folder fails the commit hook.

## notes

`S101`, `S102`, `S108` and `S310` are not codes of the standard. Tests assert and write scratch paths by design, and the line for them stays.

In ruff's patterns `*` matches `/` too, so an entry `"tests/*.py"` would set its codes aside in both folders again. The two assertions with a probe file would show it.

`S110` and `BLE001` are codes of the standard, and neither folder has a finding of them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
