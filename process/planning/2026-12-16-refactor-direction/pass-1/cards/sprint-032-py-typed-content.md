# Sprint 032 — `py.typed` is not empty

```yaml
---
id: 032
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (a zero-byte file gets its content). Written against substrate `2f3fb7fc`.

## scope

Write the one line `partial` into `src/substrate/py.typed`, which is zero bytes today. The property to check: the file is 8 bytes, the word `partial` and a newline, and `mypy` still passes.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card. There is nothing else to read: `src/substrate/py.typed` is empty.

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- none

### Invariants

- `process/signals/current.json` is not modified.
- The file stays at `src/substrate/py.typed`, tracked by git, so the wheel (`[tool.hatch.build.targets.wheel] packages = ["src/substrate"]`) and an editable install both carry it.
- No other file changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/py.typed`

### Steps

1. Write exactly eight bytes to `src/substrate/py.typed`: the seven letters `partial` followed by one newline. `printf 'partial\n' > src/substrate/py.typed` does it.

### Content assertions

- `test "$(wc -c < src/substrate/py.typed | tr -d ' ')" = 8` returns 0.
- `test "$(cat src/substrate/py.typed)" = partial` returns 0.
- `sh -c "! find src/substrate -maxdepth 1 -size 0 | grep -q ."` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_public_api.py tests/test_installed_public_examples.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design; no Python code reads this file.

## done criteria

`src/substrate/py.typed` holds `partial` and a newline, and every command above returns 0.

## notes

- Inventory instance E1. The plan: "`py.typed` carries the text PEP 561 allows (`partial`), or is generated at build time." The first is taken (deck, Settled 8): PEP 561 defines one content for the marker, the line `partial`, and a file generated at build time would be missing from the source tree that an editable install and substrate-ui's type check read.
- What the line does to a type checker: mypy's module finder reads the marker's content only inside a `*-stubs` package (`.venv/lib/python3.12/site-packages/mypy/modulefinder.py:474-485`); for an inline-typed package such as this one it tests only that the file exists.
- `tests/test_installed_public_examples.py` "exercise[s] the wheel from a clean environment" (its docstring, line 3); it is in the command list for that reason. At `2f3fb7fc` it reports `1 passed`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
