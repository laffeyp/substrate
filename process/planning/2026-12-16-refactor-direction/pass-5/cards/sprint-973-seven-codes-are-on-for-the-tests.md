---
id: 973
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 973 — seven codes are on for the tests

*Committed in substrate-ui.*

## scope

The line `tests/**` of `ruff.toml` no longer sets aside `D100`, `D400`, `PLC0415`, `PLW0603`, `ASYNC210`, `PT011` and `FBT001`, because no file under `tests/` breaks them any more.

## prerequisites

- 900, 940 (leave the lines of `ruff.toml`)
- 961 (`PLC0415`), 966 (`FBT001`), 967 (`PT011`), 969 (`ASYNC210`), 970 (`PLW0603`), 972 (`D100`, `D400`)

## context_files

- `../standards/python-form.md`, "Tooling"
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-repeated.md`, "Files that need a change of their own"
- `ruff.toml`, as card 940 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The five codes that the tests break by design stay set aside.
- No Python file changes, and no other line of `ruff.toml`.

## artifact contract

### Files created

- none

### Files modified

- `ruff.toml`

### Edits

Old:

```toml
"tests/**" = [
  "INP001", "S101", "S102", "S108", "S310",
  "S110", "BLE001", "D100", "D400", "PLC0415", "N806", "PLW0603", "ASYNC210", "PT011",
  "ANN401", "SLF001", "FBT001",
]
```

New:

```toml
"tests/**" = [
  "INP001", "S101", "S102", "S108", "S310",
  "S110", "BLE001", "N806", "ANN401", "SLF001",
]
```

### Content assertions

- The seven are on for a test, and the others off:

```
uv run --project . python -c '
import subprocess, sys
text = "import pytest\n\n\ndef read(flag: bool) -> None:\n    import os\n\n    os.getcwd()\n    with pytest.raises(ValueError):\n        read(flag)\n"
run = subprocess.run([sys.executable, "-m", "ruff", "check", "--output-format", "concise", "--stdin-filename", "tests/backend/test_probe.py", "-"], input=text, capture_output=True, text=True)
found = {code for code in ("D100", "FBT001", "PLC0415", "PT011", "INP001") if code in run.stdout}
assert found == {"D100", "FBT001", "PLC0415", "PT011"}, run.stdout
'
```

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,PLC0415,PLW0603,ASYNC210,PT011,FBT001 tests` returns 0
- `test "$(git diff HEAD --name-only)" = "ruff.toml"`

### Command exit codes

- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uvx pre-commit@4.7.0 run ruff-check --all-files` returns 0

## observation contract

None; the card changes no behavior. The commit hook and CI run `ruff check`, so both hold the seven codes in the tests from this commit on.

## rules

- The standard's "Tooling": a code still off for a folder is named there, and the card that mends the folder's last file takes it out.

## done criteria

A new finding of the seven codes in a test fails the commit hook.

## notes

Who takes out the other five:

| Code | Files left | Closed by |
| --- | --- | --- |
| `S110`, `BLE001`, `N806` | two, one and one | the cards from 986 on |
| `ANN401` | those the deck lists | the cards from 986 on |
| `SLF001` | those the deck lists | the cards from 986 on |

If `ruff check .` names a file of `tests/`, an earlier card of this pass left a finding. The builder stops there, as checklist E4 says, and adds no ignore.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One line of one file, one concept.
