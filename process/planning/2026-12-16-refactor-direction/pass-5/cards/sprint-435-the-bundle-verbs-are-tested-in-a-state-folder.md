---
id: 435
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 435 — the bundle verbs are tested in a state folder

*Committed in substrate-ui.*

## scope

`test_bundle_verbs.py` and `test_bundle_wizard.py` name the state folder in `SUBSTRATE_HOME`, as a person does, where they replaced a private function of `command_line/bundle.py`. Their imports stand at the top.

## prerequisites

- 405 (changes `command_line/bundle.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `command_line/bundle.py`
- `tests/orchestration/command_line/test_bundle_verbs.py`
- `tests/orchestration/command_line/test_bundle_wizard.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every test stays, with its name and its assertions.

## artifact contract

### Files created

- none

### Files modified

- `tests/orchestration/command_line/test_bundle_verbs.py`
- `tests/orchestration/command_line/test_bundle_wizard.py`

### Edits

**`test_bundle_verbs.py`**, lines 17–20. Old:

```python
@pytest.fixture
def bundles_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr("command_line.bundle._bundles_root_cli", lambda: tmp_path)
    return tmp_path
```

New:

```python
@pytest.fixture
def bundles_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("SUBSTRATE_HOME", str(tmp_path))
    root = tmp_path / "bundles"
    root.mkdir()
    return root
```

**`test_bundle_wizard.py`**, lines 13–20. Old:

```python
from command_line.__main__ import main
from command_line.console import EXIT_CONFIG


@pytest.fixture
def wizard_environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr("command_line.bundle._bundles_root_cli", lambda: tmp_path)
    return tmp_path
```

New:

```python
from command_line.__main__ import main
from command_line.console import EXIT_CONFIG
from topologies.session.prompt_assembly.guidance_bundles.bundles import load_bundle


@pytest.fixture
def wizard_environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("SUBSTRATE_HOME", str(tmp_path))
    return tmp_path / "bundles"
```

In three tests, these two lines go, the import and the blank line below it:

```python
    from topologies.session.prompt_assembly.guidance_bundles.bundles import load_bundle

```

### Content assertions

- `sh -c '! grep -nE "_bundles_root_cli|^ +from " tests/orchestration/command_line/test_bundle_verbs.py tests/orchestration/command_line/test_bundle_wizard.py'`

### Command exit codes

- `uv run --project . ruff check tests/orchestration/command_line` returns 0
- `uv run --project . ruff format --check tests/orchestration/command_line` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,PLC0415,SLF001,ANN401,PT011,F401,F841 tests/orchestration/command_line/test_bundle_verbs.py tests/orchestration/command_line/test_bundle_wizard.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/command_line/test_bundle_verbs.py tests/orchestration/command_line/test_bundle_wizard.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior of the app.

## rules

- 21: a test uses what a caller would use. `SUBSTRATE_HOME` is the documented way to name the state folder, and `substrate_home` reads it at each call.

## done criteria

Neither test names a private part of `bundle.py`.

## notes

`tests/orchestration/bundles/test_wizard_templates.py` replaces the same function and changes in card 436, with the module.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
