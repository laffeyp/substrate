# Sprint 251 — finish `conftest.py`

---
id: 251
status: pending
phase: 1
pass_kind: architecture
---

## scope

Replace the module docstring of the root `conftest.py` with one plain sentence that says what the module does and cites no review. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Docstrings (rule 8)"
- `conftest.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- No fixture, hook or helper changes.

## artifact contract

### Files created

none

### Files modified

- `conftest.py`

### Edits

`conftest.py`, lines 3–11. Old:

```python
"""Pytest session hygiene — clear stale bytecode before collection, give the run its own
SUBSTRATE_HOME, and print live events for real-model tests.

An editable install plus repeated cross-session runs can leave stale `.pyc` that SHADOWS edited
source (an old compiled function body runs while the source reads correct), producing PHANTOM
test failures — review #22 (Lens 5) found this nearly caused two false bug reports, including a
spurious "HIGH" one. Clearing `__pycache__` under the package before the session, and not writing
new bytecode for the run, keeps "green means green".
"""
```

New:

```python
"""Clears stale bytecode, gives the run its own `SUBSTRATE_HOME` and can print live events."""
```

### Content assertions

Each line exits 0.

```sh
grep -Fq 'gives the run its own `SUBSTRATE_HOME` and can print live events."""' conftest.py
sh -c '! grep -q "review #22" conftest.py'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check conftest.py
uv run --locked --extra dev --python 3.12 ruff format --check conftest.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml conftest.py
env SUBSTRATE_TEST_EVENTS=1 uv run --locked --extra dev --python 3.12 pytest tests/record/test_read_first_envelope.py
```

## done criteria

The module opens with the one sentence, and a test run with live events on still passes.

## notes

`SUBSTRATE_TEST_EVENTS=1` turns on the `_live_event_log` fixture, which an ordinary test run leaves off.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
