---
id: 326
status: pending
phase: 4
pass_kind: functional
---

# Sprint 326 — a reference without an attribute is refused, and a test says so

## scope

`tests/cli/test_utils.py` gains a test that a name which is not `path/to/module.py:attribute` is refused with a message that says what is expected. Today only a test of the old examples checks it.

## prerequisites

- 041, 042, 043 (create the file and leave it as it is quoted here)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/cli/test_utils.py`, as card 043 leaves it
- `src/substrate/cli/utils.py`, `load_attribute`
- `tests/examples/test_examples_through_the_command_line.py`, `test_a_name_without_a_module_path_errors_cleanly`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test of the file changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/cli/test_utils.py`

### Edits

**`tests/cli/test_utils.py`**. Old:

```python
def test_a_topology_that_is_not_named_is_refused() -> None:
    with pytest.raises(click.ClickException, match="--topology-module is required"):
        load_topology(None)
```

New:

```python
def test_a_topology_that_is_not_named_is_refused() -> None:
    with pytest.raises(click.ClickException, match="--topology-module is required"):
        load_topology(None)


def test_a_reference_without_an_attribute_is_refused() -> None:
    with pytest.raises(click.ClickException, match="expected path/to/module.py:attribute"):
        load_topology("debate")
```

### Content assertions

- `grep -q "def test_a_reference_without_an_attribute_is_refused" tests/cli/test_utils.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/cli/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/cli/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli/test_utils.py tests/cli/test_failure_surfacing.py` returns 0

## observation contract

### Expected output

- `load_topology("debate")` raises an error whose text begins with `expected path/to/module.py:attribute`.

## rules

- 10: the behavior is the command line's, so its test is in `tests/cli/`.
- 21: the test calls what the commands call.

## done criteria

The behavior is tested outside `tests/examples/`.

## notes

Card 327 removes the old test file. It also checks an attribute that does not exist; `tests/cli/test_failure_surfacing.py`, line 151, checks that already.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
