---
id: 107
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 107 — ANN401 is on for the library

## scope

`pyproject.toml` turns on ruff's `ANN401` and ignores it, by tree, in the nine packages that leave the library in pass 5, in `tests/`, `scripts/`, `research/` and `conftest.py`. The whole tree passes `ruff check`.

## prerequisites

- every card that takes an `ANN401` finding: 008, 009, 012, 016, 017, 018, 019, 020, 023, 027, 028, 032 of `events`; 053 to 062 and 064 of `readers`; 091, 098, 101, 104, 105, 106 of this group

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §7 and gate 4
- `pyproject.toml`, the `[tool.ruff.lint]` tables

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No other code is turned on or off, and no file gains a `noqa`.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Edits

**`pyproject.toml`**, line 145, the last line of `extend-select` in `[tool.ruff.lint]`. Old:

```toml
  "RUF006", "ASYNC210", "ASYNC230", "ASYNC251", "PT011",
```

New:

```toml
  "RUF006", "ASYNC210", "ASYNC230", "ASYNC251", "PT011", "ANN401",
```

**`pyproject.toml`**, the comment at the top of `[tool.ruff.lint.per-file-ignores]`. Old:

```toml
# research are not packages, and they import inside functions on purpose. The codes after N818 in these
# three trees name findings that are still there.
```

New:

```toml
# research are not packages, and they import inside functions on purpose. The codes from N818 to PT011
# in these three trees name findings that are still there. ANN401 is off outside the library: in these
# trees, in conftest.py and in the nine packages that are to leave it.
```

**`pyproject.toml`**, in `[tool.ruff.lint.per-file-ignores]`. Old:

```toml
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
```

New:

```toml
  "INP001", "PLC0415", "N818", "N801", "N802", "N806", "RUF012", "PT011", "ANN401",
]
"src/substrate/cli/**" = ["ANN401"]
"src/substrate/conformance/**" = ["ANN401"]
"src/substrate/evaluation/**" = ["ANN401"]
"src/substrate/examples/**" = ["S101", "ANN401"]
"src/substrate/installation/**" = ["ANN401"]
"src/substrate/models/**" = ["ANN401"]
"src/substrate/testing_support/**" = ["S101", "ANN401"]
"src/substrate/tools/**" = ["ANN401"]
"src/substrate/topologies/**" = ["ANN401"]
"scripts/**" = [
  "S101", "S108", "S310", "S311", "INP001", "PLC0415", "N818", "ASYNC230", "ANN401",
]
"research/**" = [
  "S101", "INP001", "PLC0415", "N818", "N802", "N806", "PLW0603", "ASYNC230", "PT011", "ANN401",
]
"research/tests/**" = ["S108"]
"research/scripts/**" = ["S108", "S310", "S311"]
"conftest.py" = ["PLC0415", "ANN401"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import tomllib; lint = tomllib.load(open('pyproject.toml', 'rb'))['tool']['ruff']['lint']; trees = {p for p, codes in lint['per-file-ignores'].items() if 'ANN401' in codes}; packages = {f'src/substrate/{n}/**' for n in ('cli', 'conformance', 'evaluation', 'examples', 'installation', 'models', 'testing_support', 'tools', 'topologies')}; raise SystemExit('ANN401' not in lint['extend-select'] or trees != packages | {'tests/**', 'scripts/**', 'research/**', 'conftest.py'})"`
- `sh -c '! git grep -n "noqa.*ANN401" -- "*.py"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 16: from here on the linter holds every signature of the library to a real type.

## done criteria

Gate 4 of the form holds.

## notes

Ruff joins the codes of every pattern that matches a file, so `models/exceptions.py`, `tools/exceptions.py` and `models/ollama/connection.py` keep their own entries beside the entry of their tree.

At `0e1cd2a3`, `ruff check --select ANN401` over the repository finds 305 places. The cards of the three groups take those of the library. The others are in `cli`, `conformance`, `examples`, `models`, `testing_support`, `tools`, `topologies`, `tests/` and `research/`. `evaluation`, `installation`, `scripts/` and `conftest.py` have none; the form names them all the same, and passes 4 and 5 take the entries out tree by tree.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
