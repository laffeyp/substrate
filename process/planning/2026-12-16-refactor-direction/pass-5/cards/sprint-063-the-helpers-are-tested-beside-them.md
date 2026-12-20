---
id: 063
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 063 — the helpers are tested in one place

## scope

`tests/substrate_tools/test_argument_decode.py` and `tests/substrate_tools/test_read_tool_arguments.py` no longer import the helpers of `utils.py` through `tool.py`. The three tests that did are covered by `test_utils.py`.

## prerequisites

- 062 (writes `test_utils.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_tools/test_utils.py`
- `tests/substrate_tools/test_argument_decode.py`
- `tests/substrate_tools/test_read_tool_arguments.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the three tests is made in `test_utils.py`.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_tools/test_argument_decode.py`
- `tests/substrate_tools/test_read_tool_arguments.py`

### Edits

Line numbers are those of the files at `de6c351f`; cards 010 and 061 change only names of packages.

**`test_argument_decode.py`**, line 45. The line goes:

```python
from substrate_tools.tool import as_boolean, positive_integer, resolve_path
```

Lines 276–280. These go, with one of the two empty pairs of lines around them:

```python
def test_kept_coercion_helpers_still_live_in_tools() -> None:
    assert as_boolean("false") is False and as_boolean("true") is True
    assert positive_integer("3", "offset", 1) == 3
    assert resolve_path(Path("/w"), "a") == Path("/w/a")
```

Lines 305–312, the end of the file. Old:

```python


def test_positive_int_defaults_and_rejects() -> None:
    assert positive_integer(None, "limit", 20) == 20
    assert positive_integer("5", "limit", 20) == 5
    for bad in (0, -1, "x"):
        with pytest.raises(ValueError, match="limit must be"):
            positive_integer(bad, "limit", 20)
```

New: nothing; the file ends with the line `assert required_parameters(name, suite)[len(args) :], name`.

**`test_read_tool_arguments.py`**, line 36. Old:

```python
from substrate_tools.tool import Tool, as_boolean
```

New:

```python
from substrate_tools.tool import Tool
```

Lines 308–311, the end of the file. Old:

```python


def test_as_bool_still_lives_in_tools() -> None:
    assert as_boolean("false") is False
```

New: nothing; the file ends with the line `assert "minimum" not in str(arguments_schema(args_cls))`.

### Content assertions

- `sh -c '! git grep -nE "as_boolean|positive_integer|resolve_path" -- tests/substrate_tools ":(exclude)tests/substrate_tools/test_utils.py"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_tools` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_tools/test_argument_decode.py tests/substrate_tools/test_read_tool_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools/test_utils.py tests/substrate_tools/test_argument_decode.py tests/substrate_tools/test_read_tool_arguments.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 12: one place tests the helpers.
- 21: the old tests asked where a helper lives; the new ones ask what it does.

## done criteria

Only `test_utils.py` tests the helpers.

## notes

Where each assertion is now: the two words of `as_boolean` in `test_a_yes_is_true` and `test_a_no_is_false_in_any_spelling`; the path in `test_a_relative_path_is_under_the_root`; the default, the number in a string and the three refusals in the four tests of `positive_integer`. No behavior loses its test.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
