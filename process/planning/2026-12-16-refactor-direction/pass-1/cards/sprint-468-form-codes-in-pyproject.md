# Sprint 468 — the form's lint codes move into `pyproject.toml`

---
id: 468
status: pending
phase: 1
pass_kind: architecture
---

## scope

Every code of `ruff-form.toml`, for rules 1 to 21 of `../standards/python-form.md`, and all its per-file ignores move into `pyproject.toml`, and `ruff-form.toml` goes. The ignores for `examples/tests/**` go too: no such folder exists. The checkable property: `ruff check`, which the commit hook and CI run, applies the form's codes to the whole repository and passes, and no tracked file outside `process/` names `ruff-form.toml`.

## prerequisites

- cards 001–460 (every file passes `ruff check --config ruff-form.toml`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`, "Tooling"
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Tooling, as installed"
- `pyproject.toml`, `ruff-form.toml`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the exemptions are those of `ruff-form.toml`, each on the same path, and no others
- every code and ignore `pyproject.toml` holds today stays, except the ignores for `examples/tests/**`, a folder that does not exist

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`
- `ruff-form.toml` (removed)

### Edits

**1.** Before the change, this returns 0:

```sh
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml .
```

**2.** `pyproject.toml`, `[tool.ruff.lint]` (lines 138–139 before card 039), old:

```toml
# W505 holds comments and docstrings to 100 columns; `ruff format` wraps the code, and strings are data.
extend-select = ["BLE", "S", "W505"]
```

New:

```toml
# W505 holds comments and docstrings to 100 columns; `ruff format` wraps the code, and strings are data.
# The codes from N999 on are the rules of standards/python-form.md that ruff can check. Six more of them
# are selected already: E402, E722, F401 and F841 by ruff's defaults, BLE001 by BLE and S110 by S.
extend-select = [
  "BLE", "S", "W505",
  "N999", "N818", "INP001", "D100", "D104", "D400", "PLC0415",
  "ERA001", "RUF012", "B006", "N801", "N802", "N806", "PLW0603", "B904", "SIM115",
  "RUF006", "ASYNC210", "ASYNC230", "ASYNC251", "PT011",
]
```

**3.** `pyproject.toml`, `[tool.ruff.lint.per-file-ignores]` (lines 148–156 before card 039), old:

```toml
# Tests assert, write scratch paths, exec fixtures and open local URLs by design.
"tests/**" = ["S101", "S102", "S108", "S310", "S110", "BLE001"]
"src/substrate/testing_support/**" = ["S101"]
"scripts/**" = ["S101", "S108", "S310", "S311"]
"src/substrate/examples/**" = ["S101"]
"examples/tests/**" = ["S102", "S108", "S310", "S110", "BLE001"]
"research/**" = ["S101"]
"research/tests/**" = ["S108"]
"research/scripts/**" = ["S108", "S310", "S311"]
```

New:

```toml
# Tests assert, write scratch paths, exec fixtures and open local URLs by design. Tests, scripts and
# research are not packages, and they import inside functions on purpose. The codes after N818 in these
# three trees name findings that are still there.
"tests/**" = [
  "S101", "S102", "S108", "S310", "S110", "BLE001",
  "INP001", "PLC0415", "N818", "N801", "N802", "N806", "RUF012", "PT011",
]
"src/substrate/testing_support/**" = ["S101"]
"scripts/**" = ["S101", "S108", "S310", "S311", "INP001", "PLC0415", "N818", "ASYNC230"]
"src/substrate/examples/**" = ["S101"]
"research/**" = [
  "S101", "INP001", "PLC0415", "N818", "N802", "N806", "PLW0603", "ASYNC230", "PT011",
]
"research/tests/**" = ["S108"]
"research/scripts/**" = ["S108", "S310", "S311"]
"conftest.py" = ["PLC0415"]
# These errors modules hold public names without the Error suffix until they are renamed.
"src/substrate/exceptions.py" = ["N818"]
"src/substrate/record/exceptions.py" = ["N818"]
"src/substrate/producer/exceptions.py" = ["N818"]
"src/substrate/models/exceptions.py" = ["N818"]
"src/substrate/tools/exceptions.py" = ["N818"]
# httpx is an optional extra; the package must load without it.
"src/substrate/models/ollama/connection.py" = ["PLC0415"]
```

**4.** Remove:

```sh
git rm ruff-form.toml
```

### Content assertions

Each returns 0.

- `test ! -e ruff-form.toml`
- `sh -c '! grep -nF "examples/tests/" pyproject.toml'`
- `sh -c '! git grep -n "ruff-form" -- . ":!process"'`

Run this before the commit, while `HEAD` still holds both old files. It prints `pyproject.toml holds all of ruff-form.toml` and returns 0: every code of the old file is on, and the ignores are those of the two old files, less `examples/tests/**`.

```sh
uv run --locked --extra dev --python 3.12 python - <<'PY'
import re
import subprocess
import tomllib
from pathlib import Path


def run(*command: str) -> str:
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout


def merge_ignores(*tables: dict[str, list[str]]) -> dict[str, set[str]]:
    merged: dict[str, set[str]] = {}
    for table in tables:
        for pattern, codes in table.items():
            merged.setdefault(pattern, set()).update(codes)
    return merged


def read_project_lint(text: str) -> dict[str, dict[str, list[str]]]:
    return tomllib.loads(text)["tool"]["ruff"]["lint"]


def read_enabled_codes(settings: str) -> set[str]:
    enabled = settings.partition("linter.rules.enabled = [\n")[2].partition("\n]")[0]
    return set(re.findall(r"\(([A-Z]+[0-9]+)\)", enabled))


old_form = tomllib.loads(run("git", "show", "HEAD:ruff-form.toml"))["lint"]
old_project = read_project_lint(run("git", "show", "HEAD:pyproject.toml"))
new_project = read_project_lint(Path("pyproject.toml").read_text(encoding="utf-8"))

settings = run("ruff", "check", "--show-settings", "src/substrate/utils.py")
codes_off = set(old_form["extend-select"]) - read_enabled_codes(settings)
if codes_off:
    raise SystemExit(f"codes lost in the move: {sorted(codes_off)}")

expected = merge_ignores(old_project["per-file-ignores"], old_form["extend-per-file-ignores"])
del expected["examples/tests/**"]
if merge_ignores(new_project["per-file-ignores"]) != expected:
    raise SystemExit("the per-file ignores differ from those of the two old files")
print("pyproject.toml holds all of ruff-form.toml")
PY
```

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check .`
- `RUN ruff format --check .`
- `RUN pytest tests/scripts/test_format_staged.py`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

One ruff configuration holds the form's codes, the whole repository passes it, and the second file is gone.

## notes

`E402`, `E722`, `F401` and `F841` are in ruff's defaults, and the groups `BLE` and `S` hold `BLE001` and `S110`, so the new list does not repeat them; the settings check above shows they are on.

`ANN401`, `SLF001` and `FBT001` are the three codes of the standard that stay off. `FORM-substrate.md`, "Tooling, as installed", names the passes that mend their findings and turn them on: pass 2 for `ANN401`, passes 3 and 4 for the other two. The ignores for `N801`, `N802`, `N806`, `RUF012`, `PT011`, `PLW0603` and `ASYNC230` outside the package last until pass 5.

The whole-repository lint runs here because the card changes its configuration. A per-file key occurs once in a TOML table, so the ignores for `tests/**`, `scripts/**` and `research/**` join the lists already there. `tests/scripts/test_format_staged.py` copies `pyproject.toml` into a scratch repository. Cards 001–460 check with `--config ruff-form.toml` and must be built before this one.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
