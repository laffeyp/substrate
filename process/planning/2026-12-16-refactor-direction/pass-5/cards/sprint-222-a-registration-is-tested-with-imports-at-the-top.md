---
id: 222
status: pending
phase: 5
pass_kind: functional
---

# Sprint 222 — the pre-registration is tested with its imports at the top

## scope

`test_assay_preregistration.py` imports at its top, and uses pytest's `tmp_path` where it made folders of its own.

## prerequisites

- 221 (changes the file)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_assay_preregistration.py`, as card 221 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test goes, and no assertion goes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_preregistration.py`

### Edits

1. Old:

```python
import json
from pathlib import Path

import pytest
```

New:

```python
import hashlib
import json
from pathlib import Path

import pytest
```

2. Old:

```python
def test_guard_rejects_reroll_of_arm_params_via_params_by_arm():
    import tempfile

    arm = _stub_arm("solver")
    locked_hash = arms_fingerprint([arm], params_by_arm={"solver": {"models": ["m1"], "n": 3}})
    with tempfile.TemporaryDirectory() as td:
        p = _write_preg(Path(td), arms_hash=locked_hash)
        with pytest.raises(PreregistrationViolationError, match="arms_mismatch"):
            guard(p, [arm], params_by_arm={"solver": {"models": ["m1"], "n": 5}})
        pre = guard(p, [arm], params_by_arm={"solver": {"models": ["m1"], "n": 3}})
        assert pre.arms_hash == locked_hash


def test_fingerprint_matches_bare_json_dumps_bytes():
    import hashlib
    import json as _json

    for cfg in [
        {"models": ["m1", "m2"], "n": 3, "margin": 0.10},
        {"assay_kind": "swebench", "arm_name": "solver", "role": "full"},
        {"nested": {"a": 1, "b": [1, 2, 3]}, "top": "value"},
    ]:
        expected = hashlib.sha256(_json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:12]
        assert fingerprint(cfg) == expected
```

New:

```python
def test_guard_rejects_reroll_of_arm_params_via_params_by_arm(tmp_path):
    arm = _stub_arm("solver")
    locked_hash = arms_fingerprint([arm], params_by_arm={"solver": {"models": ["m1"], "n": 3}})
    path = _write_preg(tmp_path, arms_hash=locked_hash)

    with pytest.raises(PreregistrationViolationError, match="arms_mismatch"):
        guard(path, [arm], params_by_arm={"solver": {"models": ["m1"], "n": 5}})

    pre = guard(path, [arm], params_by_arm={"solver": {"models": ["m1"], "n": 3}})
    assert pre.arms_hash == locked_hash


@pytest.mark.parametrize(
    "configuration",
    [
        {"models": ["m1", "m2"], "n": 3, "margin": 0.10},
        {"assay_kind": "swebench", "arm_name": "solver", "role": "full"},
        {"nested": {"a": 1, "b": [1, 2, 3]}, "top": "value"},
    ],
)
def test_fingerprint_matches_bare_json_dumps_bytes(configuration):
    written = json.dumps(configuration, sort_keys=True).encode()

    assert fingerprint(configuration) == hashlib.sha256(written).hexdigest()[:12]
```

3. Old:

```python
def test_check_arms_match_raises_on_stale_params_via_guard():
    import tempfile

    arm = _stub_arm("solver")
    correct = arms_fingerprint([arm])
    with tempfile.TemporaryDirectory() as td:
        p = _write_preg(Path(td), arms_hash=correct)
        with pytest.raises(ValueError, match="no matching arm"):
            guard(p, [arm], params_by_arm={"the_arm_i_meant_to_pass_params_for": {"n": 3}})
```

New:

```python
def test_check_arms_match_raises_on_stale_params_via_guard(tmp_path):
    arm = _stub_arm("solver")
    path = _write_preg(tmp_path, arms_hash=arms_fingerprint([arm]))

    with pytest.raises(ValueError, match="no matching arm"):
        guard(path, [arm], params_by_arm={"the_arm_i_meant_to_pass_params_for": {"n": 3}})
```

4. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/tests/assay/test_assay_preregistration.py
```

### Content assertions

- `sh -c '! grep -nE "^ +(import|from) " research/tests/assay/test_assay_preregistration.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/tests/assay/test_assay_preregistration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_preregistration.py` returns 0

## observation contract

The tests themselves; they write and read real files.

## rules

- 9: every import is at the top.
- 12: `tmp_path` is pytest's, and the other tests of the file use it.

## done criteria

The file breaks no code of the standard.

## notes

The three configurations that one test went through in a loop are three cases, so each is reported by itself.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
