---
id: 324
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 324 — the codes are on for the scripts and the tests

## scope

`pyproject.toml` sets no code of the standard aside for `scripts/`, for `conftest.py`, or for any folder of `tests/` but `record/` and `runtime/`, whose own cards take theirs out. `INP001` stays, because these folders are no packages.

## prerequisites

- 306–308, 310, 316, 318, 319, 321–323 (mend the last findings of these folders)
- 028, 085, 111, 124–133, 1126–1127, 135–136, 1141–1142, 181–184 (mend those of the other folders of `tests/`)
- 179 (the last card before this group that changes `pyproject.toml`)

## context_files

- `../standards/python-form.md`, "Tooling"
- `../sdd-kit-3/AGENTS.md`
- `pyproject.toml`, as card 179 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The lines of `research/**` do not change.
- The bandit codes the tests set aside (`S101`, `S102`, `S108`, `S310`) stay: they are no codes of the standard, and a test asserts.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Edits

Old:

```toml
# Tests assert, write scratch paths, exec fixtures and open local URLs by design. Tests, scripts and
# research are not packages, and they import inside functions on purpose. The codes from N818 to PT011
# in these three trees name findings that are still there. ANN401, SLF001 and FBT001 are off outside the
# library: in these trees, in conftest.py and in those of the nine packages to leave it that have findings.
"tests/**" = [
  "S101", "S102", "S108", "S310", "S110", "BLE001",
  "INP001", "PLC0415", "N818", "N801", "N802", "N806", "RUF012", "PT011",
  "ANN401", "SLF001", "FBT001",
]
```

New:

```toml
# Tests assert, write scratch paths, exec fixtures and open local URLs by design. Tests, scripts and
# research are not packages, so INP001 does not apply to them. Any other code of the standard that is
# set aside for a folder below names findings that are still there.
"tests/**" = ["S101", "S102", "S108", "S310", "INP001"]
"tests/record/**" = ["S110", "BLE001", "PLC0415", "N818", "N801", "N802", "N806", "RUF012", "PT011", "ANN401", "SLF001", "FBT001"]
"tests/runtime/**" = ["S110", "BLE001", "PLC0415", "N818", "N801", "N802", "N806", "RUF012", "PT011", "ANN401", "SLF001", "FBT001"]
```

Old:

```toml
"scripts/**" = [
  "S101", "S108", "S310", "S311", "INP001", "PLC0415", "N818", "ASYNC230",
  "ANN401", "SLF001", "FBT001",
]
```

New:

```toml
"scripts/**" = ["INP001"]
```

Old:

```toml
"conftest.py" = ["PLC0415", "ANN401", "SLF001", "FBT001"]
```

New:

```toml
"conftest.py" = ["INP001"]
```

### Content assertions

- `python3 -c 'import tomllib; from pathlib import Path; config = tomllib.loads(Path("pyproject.toml").read_text()); assert config["tool"]["ruff"]["lint"]["per-file-ignores"]["conftest.py"] == ["INP001"]'`
- The codes are on where they were off, and still off for the two folders:

```
uv run --locked --extra dev --python 3.12 python -c '
import subprocess, sys
text = "\"\"\"Says.\"\"\"\n\n\ndef f(flag: bool) -> None:\n    import os\n\n    os.getcwd()\n"
def found(name):
    return subprocess.run([sys.executable, "-m", "ruff", "check", "--output-format", "concise", "--stdin-filename", name, "-"], input=text, capture_output=True, text=True).stdout
for name in ("scripts/a.py", "conftest.py", "tests/bus/test_a.py", "tests/test_a.py"):
    assert "FBT001" in found(name) and "PLC0415" in found(name) and "INP001" not in found(name), name
for name in ("tests/record/test_a.py", "tests/runtime/test_a.py"):
    assert "FBT001" not in found(name), name
'
```

### Command exit codes

- `uv lock --check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 scripts conftest.py tests --exclude tests/record --exclude tests/runtime` returns 0

## observation contract

None; the card changes no behavior.

## rules

- the standard's "Tooling": the step that mends the last module of a folder takes its ignore out, and `INP001` does not apply to test and script folders.

## done criteria

A new finding in a script or in a test of these folders fails the commit hook.

## notes

E5 correction, 2026-12-20: the synthetic `conftest.py` probe found INP001 after its whole ignore was removed. It is pytest configuration, not a package; retain only INP001 there as the scope requires, while turning on every behavioral code. A read-only Ruff override reproduced INP001 together with the required FBT001 and PLC0415 findings. The assertion now checks the exact one-code exception. Superseded 134 and 180 in the prerequisite ranges are replaced by their reviewed cards.

`S101`, `S108`, `S310` and `S311` had no finding in `scripts/` at `28afd394`, so nothing is set aside for them there.

Card 349 takes out the lines of `tests/record/**` and `tests/runtime/**`.

The edit quotes the comment as it is at `28afd394`, and no card before 221 changes it. If a card of the research groups is built before this one and has changed the comment, its words about research are kept.

If `ruff check` names a file of `tests/` outside this group, the card of that file's group left a finding; the builder stops there, as checklist E4 says.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
