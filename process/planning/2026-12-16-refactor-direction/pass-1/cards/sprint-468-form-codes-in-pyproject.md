# Sprint 468 — the form's lint codes move into `pyproject.toml`

---
id: 468
status: pending
phase: 1
pass_kind: architecture
---

## scope

The eight codes of `ruff-form.toml` and its per-file ignores move into `pyproject.toml`, and `ruff-form.toml` goes. The ignores for `examples/tests/**` go too: no such folder exists. The checkable property: `ruff check`, which the commit hook and CI run, applies the form's codes to the whole repository and passes, and no tracked file outside `process/` names `ruff-form.toml`.

## prerequisites

- cards 001–460 (every file passes `ruff check --config ruff-form.toml`)

## context_files

- `../sdd-kit-3/AGENTS.md`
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
# The codes from N999 on are the rules of standards/python-form.md that ruff can check.
extend-select = [
  "BLE", "S", "W505",
  "N999", "N818", "INP001", "D100", "D104", "D400", "E402", "PLC0415",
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
# research are not packages, and they import inside functions on purpose.
"tests/**" = ["S101", "S102", "S108", "S310", "S110", "BLE001", "INP001", "PLC0415", "N818"]
"src/substrate/testing_support/**" = ["S101"]
"scripts/**" = ["S101", "S108", "S310", "S311", "INP001", "PLC0415", "N818"]
"src/substrate/examples/**" = ["S101"]
"research/**" = ["S101", "INP001", "PLC0415", "N818"]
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
- `uv run --locked --extra dev --python 3.12 python -c "import tomllib; r = tomllib.load(open('pyproject.toml', 'rb'))['tool']['ruff']['lint']; assert set(r['extend-select']) == {'BLE', 'S', 'W505', 'N999', 'N818', 'INP001', 'D100', 'D104', 'D400', 'E402', 'PLC0415'}; i = r['per-file-ignores']; assert sorted(p for p in i if 'N818' in i[p] and p.startswith('src')) == ['src/substrate/exceptions.py', 'src/substrate/models/exceptions.py', 'src/substrate/producer/exceptions.py', 'src/substrate/record/exceptions.py', 'src/substrate/tools/exceptions.py']; assert [p for p in i if 'PLC0415' in i[p] and p.startswith('src')] == ['src/substrate/models/ollama/connection.py']"`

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

The whole-repository lint runs here because the card changes its configuration. A per-file key occurs once in a TOML table, so the ignores for `tests/**`, `scripts/**` and `research/**` join the lists already there. `tests/scripts/test_format_staged.py` copies `pyproject.toml` into a scratch repository. Cards 001–460 check with `--config ruff-form.toml` and must be built before this one.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
