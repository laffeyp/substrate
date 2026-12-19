---
id: 332
status: pending
phase: 4
pass_kind: functional
---

# Sprint 332 — the installed wheel is tested without the old examples

## scope

`tests/test_installed_public_examples.py` checks in the installed wheel what stays there: the three modules of `substrate.examples`, their manifests and templates, and `code_review` with its record. It checks that the top-level `examples` is not installed, and its run from the installed command is the code review's.

## prerequisites

- none; the modules it names exist before and after the old examples go

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/test_installed_public_examples.py`
- `src/substrate/topologies/code_review/ci_configuration.py`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "What pass 4 changes in the tree above"

## signal contract

### Emits

- no tag of the vocabulary; the test builds, installs and runs the package

### Consumes

- the files under `context_files`

### Invariants

- The checks of the environment, the manifests, the bundles and the templates do not change.

## artifact contract

### Files created

- none

### Files modified

- `tests/test_installed_public_examples.py`

### Edits

Line numbers are those of the file at `2a33cd0b`.

**`tests/test_installed_public_examples.py`**, lines 40–43. Old:

```python
from substrate import RUN_FINALISED, RUN_STARTED, Topology, read_first_envelope, read_last_envelope
from substrate.examples import ci_configurations
from substrate.models.token_count import count_tokens
```

New:

```python
from substrate import RUN_FINALISED, RUN_STARTED, read_first_envelope, read_last_envelope
from substrate.models.token_count import count_tokens
```

**`tests/test_installed_public_examples.py`**, the list of modules. Old:

```python
for name in (
    "best_of_n_verified",
    "code_evolution",
    "conversation.score",
    "fanout_review",
    "research_sweep",
    "spec_references.walkthrough",
    "tool_loop.calculator",
):
```

New:

```python
for name in ("best_of_n_verified", "fanout_review", "research_sweep"):
```

**`tests/test_installed_public_examples.py`**, the CI configurations and the records. Old:

```python
assert len(ci_configurations.CI_CONFIGURATIONS) == 10
records = [RECORD, ci_configurations.record_path("tool_loop")]
for name, factory in ci_configurations.CI_CONFIGURATIONS.items():
    assert isinstance(factory(), Topology), name
    records.append(ci_configurations.record_path(name))
for record in records:
    assert record.resolve().is_relative_to(site_packages), record
    assert (record / "manifest.json").is_file(), record
    first = read_first_envelope(record)
    last = read_last_envelope(record)
    assert first and first["kind"] == RUN_STARTED, record
    assert last and last["kind"] == RUN_FINALISED, record

assert importlib.util.find_spec("substrate.language") is None
for name in ("daemon", "launch", "orchestration", "server", "substrate_ui", "topologies"):
```

New:

```python
assert RECORD.resolve().is_relative_to(site_packages), RECORD
assert (RECORD / "manifest.json").is_file(), RECORD
first = read_first_envelope(RECORD)
last = read_last_envelope(RECORD)
assert first and first["kind"] == RUN_STARTED, RECORD
assert last and last["kind"] == RUN_FINALISED, RECORD

assert importlib.util.find_spec("substrate.language") is None
for name in (
    "daemon",
    "examples",
    "launch",
    "orchestration",
    "server",
    "substrate_ui",
    "topologies",
):
```

**`tests/test_installed_public_examples.py`**, the last lines of the probe. Old:

```python
module = Path(ci_configurations.__file__).resolve()
assert module.is_relative_to(site_packages), module
print(json.dumps({"module": str(module), "record": str(ci_configurations.record_path("debate"))}))
"""
```

New:

```python
print(json.dumps({"record": str(RECORD)}))
"""

_REVIEW = """
from substrate.topologies.code_review.ci_configuration import ci_configuration

topology = ci_configuration()
"""
```

**`tests/test_installed_public_examples.py`**, the run from the installed command. Old:

```python
    cli = str(venv / "bin" / "substrate")
    fresh = tmp_path / "debate.record"
    output = _run(
        cli,
        "run",
        "--topology-module",
        f"{paths['module']}:debate",
```

New:

```python
    cli = str(venv / "bin" / "substrate")
    module = tmp_path / "review.py"
    module.write_text(_REVIEW, encoding="utf-8")
    fresh = tmp_path / "review.record"
    output = _run(
        cli,
        "run",
        "--topology-module",
        f"{module}:topology",
```

### Content assertions

- `sh -c '! grep -nE "ci_configurations|spec_references|debate|calculator|code_evolution" tests/test_installed_public_examples.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/test_installed_public_examples.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/test_installed_public_examples.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_installed_public_examples.py` returns 0

## observation contract

### Driving steps

- The wheel is built and installed in an empty environment; `substrate run` runs a module that takes the code review from the installed package; `substrate replay --level 2` reads the fresh record and the installed one.

### Expected output

- The folder of the fresh record, and `[OK] Level 2 replay successful.` twice.

## rules

- 12: the installed run uses the CI configuration of `code_review`, which the wheel holds.
- 21: the test uses the package as a person who installed it does.

## done criteria

The test passes before and after the old examples go.

## notes

C12: the test is kept. What it named and this pass moves is out of the wheel: the CI configurations and the records of the examples, which the checkout tests in `test_committed_records.py`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
