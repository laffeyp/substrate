---
id: 900
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 900 — the codes of the standard are on

*Committed in substrate-ui.*

## scope

`ruff.toml` selects every code of the standard for the whole repository. What is set aside is named for the harness and the tests, whose groups close it, and for the frozen inputs of the gates.

## prerequisites

- 1143–1145, 402–619, 626–645 (bring the app's Python to the codes)
- every card of `writer-app-scripts-a` that changes Python, 851 and after
- 876–887, 889–895

## context_files

- `../standards/python-form.md`, "Tooling"
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Errors, internal code, tooling"
- `ruff.toml`
- `.pre-commit-config.yaml`, `ruff-check`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every rule that was on stays on, with its settings: ruff's defaults, `BLE`, `S`, `W505`, the two codes set aside for the repository, the line length and the folders passed over.
- No Python file changes.

## artifact contract

### Files created

- none

### Files modified

- `ruff.toml`

### Edits

Old:

```toml
# ruff's defaults plus BLE (blind except) and S (bandit), as the kernel (lens audit F008).
# W505 holds comments and docstrings to 100 columns; `ruff format` wraps the code, and strings are data.
extend-select = ["BLE", "S", "W505"]
```

New:

```toml
# ruff's defaults plus BLE (blind except) and S (bandit), as the kernel.
# W505 holds comments and docstrings to 100 columns; `ruff format` wraps the code, and strings are data.
# The codes from N999 on are the rules of standards/python-form.md that ruff can check. Six more of them
# are selected already: E402, E722, F401 and F841 by ruff's defaults, BLE001 by BLE and S110 by S.
extend-select = [
  "BLE", "S", "W505",
  "N999", "N818", "INP001", "D100", "D104", "D400", "PLC0415",
  "ERA001", "RUF012", "B006", "N801", "N802", "N806", "PLW0603", "B904", "SIM115",
  "RUF006", "ASYNC210", "ASYNC230", "ASYNC251", "PT011", "ANN401", "SLF001", "FBT001",
]
```

Old:

```toml
[lint.per-file-ignores]
# Frozen files the editor gates open as they are.
"harness/fixtures/code/**" = ["W505"]
"tests/**" = ["S101", "S102", "S108", "S310", "S110", "BLE001"]
```

New:

```toml
[lint.per-file-ignores]
# Scripts, tests and the harness are not packages, so INP001 does not apply to them.
"scripts/**" = ["INP001"]
# Findings that are still there, until the cards of the harness mend them: PLC0415 and ANN401.
"harness/**" = ["INP001", "PLC0415", "ANN401"]
# Frozen files the editor gates open as they are: two modules copied from an earlier substrate, whose
# bytes the gates compare. They keep these codes for good.
"harness/fixtures/code/**" = ["W505", "PLC0415", "ANN401", "N818"]
# Tests assert, run text they write, name scratch paths and open local URLs by design. The codes from
# S110 on name findings that are still there, until the cards of the tests mend them.
"tests/**" = [
  "INP001", "S101", "S102", "S108", "S310",
  "S110", "BLE001", "D100", "D400", "PLC0415", "N806", "PLW0603", "ASYNC210", "ASYNC251", "PT011",
  "ANN401", "SLF001", "FBT001",
]
```

### Content assertions

- The codes are on for the app and its scripts, and off only where this card names them:

```
uv run --project . python -c '
import subprocess, sys
text = "\"\"\"Says.\"\"\"\n\nfrom typing import Any\n\n\nclass Broken(Exception):\n    pass\n\n\ndef read(flag: bool, value: Any) -> None:\n    import os\n\n    os.getcwd()\n"
def found(name):
    run = subprocess.run([sys.executable, "-m", "ruff", "check", "--config", "ruff.toml", "--output-format", "concise", "--stdin-filename", name, "-"], input=text, capture_output=True, text=True)
    return {code for code in ("INP001", "N818", "FBT001", "ANN401", "PLC0415") if code in run.stdout}
everything = {"N818", "FBT001", "ANN401", "PLC0415"}
for name in ("scripts/checks/probe.py", "scripts/generate/probe.py", "scripts/release/probe.py", "scripts/development/probe.py", "scripts/archive/probe.py", "server.py", "backend/probe.py", "topologies/probe.py", "command_line/probe.py"):
    assert found(name) >= everything, (name, found(name))
assert found("made_up/probe.py") == everything | {"INP001"}
assert found("harness/observation/probe.py") == {"N818", "FBT001"}
assert found("harness/fixtures/code/probe.py") == {"FBT001"}
assert found("tests/backend/probe.py") == {"N818"}
'
```

- Nothing that was selected is lost:

```
bash -c '
set -eu
old=$(mktemp -d)
git show HEAD:ruff.toml > "$old/ruff.toml"
rules() { uv run --project . ruff check --config "$1" --show-settings server.py | sed -n "/^linter.rules.enabled/,/^\]/p" | sort; }
rules "$old/ruff.toml" > "$old/before"; rules ruff.toml > "$old/after"
test -s "$old/before"
test -z "$(comm -23 "$old/before" "$old/after")"
test "$(comm -13 "$old/before" "$old/after" | wc -l)" -ge 24
'
```

### Command exit codes

- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 scripts server.py signals_gen.py vulture_whitelist.py backend topologies command_line` returns 0
- `uvx pre-commit@4.7.0 run ruff-check --all-files` returns 0

## observation contract

None; the card changes no behavior. The commit hook and CI run `ruff check`, so both hold the codes from this commit on.

## rules

- The standard's "Tooling": the codes the rules name, and no others; `INP001` does not apply to folders that are no packages; a code still off for a folder is named there, and the card that mends the folder's last file takes it out.

## done criteria

A new finding in the app's code or in a script fails the commit hook, and every code set aside has a folder and a reason.

## notes

Who takes out what is set aside:

| Line | Codes | Closed by |
| --- | --- | --- |
| `harness/**` | `PLC0415`, `ANN401` | `harness`, cards 901–940 |
| `tests/**` | `S110` to `FBT001` | `app-tests-daemon` (941–1020) and `app-tests-session` (1021–1080); the later of the two takes the line down to `INP001`, `S101`, `S102`, `S108`, `S310` |
| `harness/fixtures/code/**` | all four | nobody; the files are inputs, read byte for byte |
| `scripts/**` | `INP001` | nobody; the standard says it does not apply |

Measured at `c8944615` with the standard's codes: `tests/` has 556 findings under those twelve codes; `harness/` outside its frozen inputs has 16, all `PLC0415` or `ANN401`; the two frozen files have 39, under `N818`, `PLC0415` and `ANN401`.

If `ruff check .` names a file outside `harness/` and `tests/`, the card of that file's group left a finding. The builder stops there, as checklist E4 says, and adds no ignore.

`harness/fixtures/code/` has its own `pyproject.toml`. `ruff check --stdin-filename` under that path reads it unless `--config ruff.toml` is given; the probe passes `--config` so it tests this card's ignores. `tests/**` also sets `ASYNC251` aside: `tests/orchestration/registry/test_append_event.py:214` is one `time.sleep` in an async function, the same family as `ASYNC210`.

The card takes the last number of its block because it runs last of the group. 888 and 896 to 899 are unused.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
