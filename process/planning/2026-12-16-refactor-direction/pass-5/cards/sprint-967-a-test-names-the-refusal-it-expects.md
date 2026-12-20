---
id: 967
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 967 — a test names the refusal it expects

*Committed in substrate-ui.*

## scope

The eight places where a test expects a bare `ValueError` or `OSError` say which one: each gives `match` the words the code under test raises today.

## prerequisites

- 567 (writes the checks of a manifest again, with their texts)
- 941–957 (the places of the files)
- 966 (changes `test_one_shot_runs_report.py`)

## context_files

- `../standards/python-form.md`, rule 21
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_management/session_catalog/manifest.py`, the texts of a refused position
- `topologies/session/prompt_assembly/fragments.py`, `control_fragments`
- the four tests below

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Each test expects the class it expected.
- No code outside `tests/` changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/backend/drivers/test_daemon_descriptor_bound.py`, three places
- `tests/topologies/session/prompt_assembly/test_length_tone_controls.py`, three
- `tests/topologies/session/prompt_assembly/test_handoff_control.py`, one
- `tests/backend/applications/test_one_shot_runs_report.py`, one

### Edits

1. **`tests/backend/drivers/test_daemon_descriptor_bound.py`**. `refuse(code)` raises `OSError(code, os.strerror(code))`, whose text begins with its number. In the order of the file. Old:

```python
            for _ in range(500):
                with pytest.raises(OSError):
```

New:

```python
            for _ in range(500):
                with pytest.raises(OSError, match=os.strerror(errno.EMFILE)):
```

Old:

```python
            for _ in range(3):
                with pytest.raises(OSError):
```

New:

```python
            for _ in range(3):
                with pytest.raises(OSError, match=os.strerror(errno.ENFILE)):
```

Old:

```python
            patch.setattr(socketserver.TCPServer, "get_request", refuse(errno.ECONNABORTED))
            with pytest.raises(OSError):
```

New:

```python
            patch.setattr(socketserver.TCPServer, "get_request", refuse(errno.ECONNABORTED))
            with pytest.raises(OSError, match=os.strerror(errno.ECONNABORTED)):
```

2. **`tests/topologies/session/prompt_assembly/test_length_tone_controls.py`**. Old:

```python
    with pytest.raises(ValueError):
        control_fragments("warm", "neutral")
```

New:

```python
    with pytest.raises(ValueError, match="'warm' is not a valid LengthPosition"):
        control_fragments("warm", "neutral")
```

Old:

```python
    with pytest.raises(ValueError):
        reg.manifest_edits.set_controls("s_a", length="enormous", tone=None)
    with pytest.raises(ValueError):
        reg.catalog.create(
```

New:

```python
    with pytest.raises(ValueError, match="length must be one of .*; got 'enormous'"):
        reg.manifest_edits.set_controls("s_a", length="enormous", tone=None)
    with pytest.raises(ValueError, match="tone must be one of"):
        reg.catalog.create(
```

3. **`tests/topologies/session/prompt_assembly/test_handoff_control.py`**. Old:

```python
    with pytest.raises(ValueError):
        control_fragments("normal", "neutral", "sometimes")
```

New:

```python
    with pytest.raises(ValueError, match="'sometimes' is not a valid HandoffPosition"):
        control_fragments("normal", "neutral", "sometimes")
```

4. **`tests/backend/applications/test_one_shot_runs_report.py`**, in `test_an_awaited_run_that_raises_to_its_waiting_caller_closes_as_failed`. Old:

```python
    with pytest.raises(ValueError):
```

New:

```python
    with pytest.raises(ValueError, match="the run raised"):
```

5. The format:

```
uv run --project . ruff format tests/backend/drivers/test_daemon_descriptor_bound.py tests/topologies/session/prompt_assembly/test_length_tone_controls.py tests/topologies/session/prompt_assembly/test_handoff_control.py tests/backend/applications/test_one_shot_runs_report.py
```

### Content assertions

- `uv run --project . ruff check --isolated --select PT011 tests` returns 0
- `test "$(git diff HEAD --name-only | wc -l)" -eq 4`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python -m pytest tests/backend/drivers/test_daemon_descriptor_bound.py tests/topologies/session/prompt_assembly/test_length_tone_controls.py tests/topologies/session/prompt_assembly/test_handoff_control.py tests/backend/applications/test_one_shot_runs_report.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 21: a bare `ValueError` passes for any mistake in the test itself. The words say that the code refused, and why.

## done criteria

Ruff finds no error matched too broadly under `tests/`.

## notes

Each of the eight asks more than before, and that is what `PT011` asks for. The deck names it as a difference. The words are those the code raises today.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] The same change at eight places, one concept.
