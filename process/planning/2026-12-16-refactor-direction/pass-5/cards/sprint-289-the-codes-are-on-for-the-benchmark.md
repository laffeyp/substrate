---
id: 289
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 289 — the codes are on for the benchmark

## scope

`pyproject.toml` sets no code aside for `research/swebench/` and its tests, but for the four modules that import an optional extra inside a function, each named with that reason.

## prerequisites

- 261 to 288 (bring the modules and the tests to the codes)
- 250 (narrows `"research/**"`, and leaves the two lines this card takes out)

## context_files

- `../standards/python-form.md`, rule 9 and "Tooling"
- `../sdd-kit-3/AGENTS.md`
- `pyproject.toml`, `[tool.ruff.lint.per-file-ignores]`, as card 250 leaves it
- `research/swebench/predictions.py`, `verify_constants`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The lines of the other trees do not change.
- `INP001` stays off for `research/`, which is no package, and `S101` and `S108` for its tests, which assert and name scratch paths.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Edits

**`pyproject.toml`**. Old:

```toml
"research/swebench/**" = ["S101", "PLC0415", "N818", "N806", "ANN401", "FBT001"]
"research/tests/swebench/**" = ["PLC0415", "N802", "PT011", "SLF001"]
```

New:

```toml
# `swebench` and `httpx` are optional extras; these four modules must load without them.
"research/swebench/confirmatory.py" = ["PLC0415"]
"research/swebench/harness.py" = ["PLC0415"]
"research/swebench/predictions.py" = ["PLC0415"]
"research/swebench/solver/docker_test_runner.py" = ["PLC0415"]
```

### Content assertions

- `sh -c '! grep -nE "^\"research/(tests/)?swebench/\*\*\"" pyproject.toml'`
- `sh -c 'test "$(grep -cE "^\"research/swebench/.*\.py\" = \[\"PLC0415\"\]$" pyproject.toml)" -eq 4'`
- Each of the four imports nothing inside a function but its extra:

```
sh -c '! grep -nE "^ +(from|import) " research/swebench/confirmatory.py research/swebench/harness.py research/swebench/predictions.py research/swebench/solver/docker_test_runner.py | grep -vE "import httpx|swebench\.harness"'
```

- Without an extra installed, every module loads:

```
uv run --locked --extra dev --python 3.12 python -c '
from importlib import import_module
from importlib.util import find_spec
from pathlib import Path
assert find_spec("swebench") is None
for path in sorted(Path("research/swebench").rglob("*.py")):
    import_module(".".join(path.with_suffix("").parts).removesuffix(".__init__"))
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` returns 0
- `uv lock --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 9: a package declared only as an extra is imported inside the function that uses it, and the file is named in the ignores with that reason.

## done criteria

No ignore by tree is left for the files of the benchmark.

## notes

`predictions.py` was read against rules 11 to 21 and does not change: `verify_constants` compares the names of three keys with those of the installed harness, and does nothing where there is none.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
