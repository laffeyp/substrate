---
id: 286
status: pending
phase: 5
pass_kind: functional
---

# Sprint 286 — the firewall is tested in one file

## scope

The test of the firewall that stands among the tests of the oracles goes to the firewall's own file, where three of its five cases stand already. The tests that are left import at their top and say which error they expect.

## prerequisites

- 013 (changes the imports of `test_assay_swebench.py`)
- 265 (changes the tests of the firewall)
- 268, 269 (change `test_assay_swebench.py`)

## context_files

- `../standards/python-form.md`, rules 9, 12 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/test_assay_swebench.py`, as card 269 leaves it
- `research/tests/swebench/solver/test_swebench_firewall_parser.py`, as card 265 leaves it

## signal contract

### Emits

- none — tests only

### Consumes

- the files under `context_files`

### Invariants

- Each of the five cases is still asserted.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_assay_swebench.py`
- `research/tests/swebench/solver/test_swebench_firewall_parser.py`

### Edits

1. **`research/tests/swebench/test_assay_swebench.py`**. Old:

```python
from research.swebench.oracles import (
    model_patch_from_record,
    swebench_oracle,
    swebench_record_oracle,
)
```

New:

```python
from research.swebench.oracles import (
    model_patch_from_record,
    suspect_files_from_record,
    swebench_oracle,
    swebench_record_oracle,
)
```

Old:

```python
    with pytest.raises(ValueError):
        read_run_report(bad)
```

New:

```python
    with pytest.raises(ValueError, match="schema_version 2 expected; got 1"):
        read_run_report(bad)
```

Old:

```python
def test_suspect_files_from_record_reads_last_suspects():
    from research.swebench.oracles import suspect_files_from_record

    rec = _record(
```

New:

```python
def test_suspect_files_from_record_reads_last_suspects():
    rec = _record(
```

The function `test_firewall_check_both_test_id_formats` goes, from its `def` to its last line, `assert firewall_check(django_leak)[0] is False`, with the two empty lines after it.

2. **`research/tests/swebench/solver/test_swebench_firewall_parser.py`**. Old:

```python
def test_parseable_unittest_id_added_by_test_patch_passes() -> None:
```

New:

```python
def test_a_fix_that_changes_a_file_of_the_tests_fails() -> None:
    ok, reason = firewall_check(
        _instance(
            patch="+++ b/tests/test_m.py\n",
            test_patch="+++ b/tests/test_m.py\n",
            fail_to_pass=["tests/test_m.py::test_new"],
        )
    )
    assert ok is False
    assert reason == "patch and test_patch share files (grade leak): ['tests/test_m.py']"


def test_real_django_shape_in_another_file_fails() -> None:
    ok, _reason = firewall_check(
        _instance(
            patch="+++ b/django/contrib/auth/forms.py\n",
            test_patch="+++ b/tests/auth_tests/other_file.py\n",
            fail_to_pass=[
                "test_link_to_password_reset_in_helptext_via_to_field "
                "(auth_tests.test_forms.UserChangeFormTest)"
            ],
        )
    )
    assert ok is False


def test_parseable_unittest_id_added_by_test_patch_passes() -> None:
```

### Content assertions

- `sh -c '! grep -nE "firewall_check|^ +(from|import) " research/tests/swebench/test_assay_swebench.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/tests/swebench/test_assay_swebench.py research/tests/swebench/solver/test_swebench_firewall_parser.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

## observation contract

None; the card changes tests of pure functions.

## rules

- 12, 21: each case is asserted once, beside the others of its function.

## done criteria

`firewall_check` is tested in its own file alone.

## notes

Where the five cases are now: a test the patch adds, in `test_parseable_pytest_id_added_by_test_patch_passes`; one it does not add, in `test_parseable_pytest_id_missing_from_test_patch_fails`; the Django form that is added, in `test_real_django_shape_passes`; and the two that this card writes.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two test files, one concept.
