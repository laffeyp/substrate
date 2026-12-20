---
id: 1112
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1112 — the gate of the runtime knows one package of test helpers

*Committed in substrate-ui.*

## scope

The import gate of `fetch-python-runtime.sh` passes over the test helpers of `substrate_testing` and no longer over `testing_support`, a folder that substrate has no more. The app's `.venv` holds substrate as card 1081 leaves it.

## prerequisites

- 1081 to 1110, committed in substrate (1081 takes `src/substrate/testing_support/` away)
- 402 (writes `is_test_helper`), 851, 864 (the script's place and its description), 949 (the test's place)

## context_files

- `../standards/python-form.md`, rules 11 and 14
- `../sdd-kit-3/AGENTS.md`
- `scripts/release/fetch-python-runtime.sh`, as card 864 leaves it
- `tests/scripts/test_runtime_packaging.py`, as card 972 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The gate imports every module of every package of the wheel but a `__main__`, and, of `substrate_testing`, all but what stands outside `conformance`.
- A module named `testing_support` would be imported like any other. The wheel has none.

## artifact contract

### Files created

- none

### Files modified

- `scripts/release/fetch-python-runtime.sh`
- `tests/scripts/test_runtime_packaging.py`

### Edits

1. Substrate is installed again, without its old paths: `bash scripts/release/install-local-substrate.sh`

2. **`scripts/release/fetch-python-runtime.sh`**, in the text `IMPORT_GATE`. Old:

```python
def is_test_helper(module):
    parts = module.split('.')
    return parts[-1] == 'testing_support' or (
        parts[0] == 'substrate_testing' and parts[1] != 'conformance'
    )
```

New:

```python
def is_test_helper(module):
    package, member = module.split('.')[:2]
    return package == 'substrate_testing' and member != 'conformance'
```

3. **`tests/scripts/test_runtime_packaging.py`**, in `test_gate_imports_production_packages_and_skips_test_helpers`. These two lines go:

```python
        "substrate/testing_support/__init__.py",
        "substrate/production/testing_support.py",
```

4. The format: `uv run --project . ruff format tests/scripts/test_runtime_packaging.py`

### Content assertions

- `sh -c '! git grep -n "testing_support" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)captures" ":(exclude)handoffs" ":(exclude)harness/fixtures" ":(exclude)BLACKBOARD.md" ":(exclude)KIT_DIARY.md" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'`
- The installed substrate has no old path:

```
uv run --project . python -c '
from importlib.util import find_spec
old = ("cli", "evaluation", "installation", "models", "testing_support", "tools", "topologies")
assert [name for name in old if find_spec(f"substrate.{name}")] == []
assert find_spec("examples") is None
'
```

### Command exit codes

- `bash -n scripts/release/fetch-python-runtime.sh` returns 0
- `uvx pre-commit@4.7.0 run shellcheck --files scripts/release/fetch-python-runtime.sh` returns 0
- `uv run --project . ruff check tests/scripts/test_runtime_packaging.py` returns 0
- `uv run --project . ruff format --check tests/scripts/test_runtime_packaging.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/scripts/test_runtime_packaging.py tests/scripts/test_installed_substrate_boundary.py tests/topologies/session/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_runtime_packaging.py` cuts the gate out of the script and runs it over made-up packages: the helpers it must pass over end the program when they are imported.

## rules

- 11: a case that cannot come up is not tested for.

## done criteria

Nothing live in the app names `testing_support`, and the app's own packages import against a substrate without its old paths.

## notes

`pkgutil.iter_modules` is called with the prefix of a package, so every name has two parts at the least.

`npm run pack:runtime` runs the whole script at the close of the pass, with the packed app.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One function and its test, one concept.
