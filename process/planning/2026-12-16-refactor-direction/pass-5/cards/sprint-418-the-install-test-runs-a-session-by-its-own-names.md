---
id: 418
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 418 — the test of the install runs a session by its own names

*Committed in substrate-ui.*

## scope

`tests/test_installed_substrate_boundary.py` runs its headless session with names imported from their homes, and compares no object with `substrate_boundary`.

## prerequisites

- 1145 (changes the file)
- 407 (the app imports the package of the language models)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/test_installed_substrate_boundary.py`, as card 1145 leaves it
- `topologies/session/topology_configuration.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The session runs with the settings it has today, and every assertion on its record stays.

## artifact contract

### Files created

- none

### Files modified

- `tests/test_installed_substrate_boundary.py`

### Edits

In `_run_topologies`. Old:

```python
    import substrate
    import substrate_boundary as ui
    from substrate import Initial, Producer, Runtime, Topology, read_record
    from topologies.session.language_analysis import view

    assert Path(substrate.__file__).resolve() == installed_origin
    assert ui.Runtime is Runtime
```

New:

```python
    import substrate
    from substrate import Initial, Producer, Runtime, Topology, read_record
    from substrate_language_models.deterministic_responder import DeterministicResponder
    from topologies.session.events import UserMessage
    from topologies.session.language_analysis import view
    from topologies.session.topology_configuration import SessionConfig
    from topologies.session.topology_definition import session_topology

    assert Path(substrate.__file__).resolve() == installed_origin
```

Old:

```python
    assert ui.language_view is view.language_view
    assert Path(view.__file__).resolve().is_relative_to(UI / "topologies" / "session")
```

New:

```python
    assert Path(view.__file__).resolve().is_relative_to(UI / "topologies" / "session")
```

Old:

```python
    message = ui.UserMessage(
        text=user_text, turn_index=0, assembled_prompt=user_text, slash_source="chat"
    )
    session = ui.session_topology(
        driver=ui.DeterministicResponder(menu=[model_text]),
        driver_name="deterministic",
        driver_context_tokens=4096,
        seed="",
        tools={},
        session_id="s_installed_boundary",
        workspace_path=str(root),
        language=True,
    )
    session_root = root / "session"
    result = await ui.Runtime(session_root, persistent=True).resume(session, resume_event=message)
```

New:

```python
    message = UserMessage(
        text=user_text, turn_index=0, assembled_prompt=user_text, slash_source="chat"
    )
    session = session_topology(
        config=SessionConfig(
            driver=DeterministicResponder(menu=[model_text]),
            driver_name="deterministic",
            driver_context_tokens=4096,
            seed="",
            tools={},
            session_id="s_installed_boundary",
            workspace_path=str(root),
            language=True,
        )
    )
    session_root = root / "session"
    result = await Runtime(session_root, persistent=True).resume(session, resume_event=message)
```

Old:

```python
    language = ui.language_view(session_root)
```

New:

```python
    language = view.language_view(session_root)
```

### Content assertions

- `sh -c '! grep -nE "substrate_boundary( as|$)|\bui\.[A-Za-z]" tests/test_installed_substrate_boundary.py'`

### Command exit codes

- `uv run --project . ruff check tests/test_installed_substrate_boundary.py` returns 0
- `uv run --project . ruff format --check tests/test_installed_substrate_boundary.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check tests/test_installed_substrate_boundary.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/test_installed_substrate_boundary.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

The test starts an interpreter without site-packages, gives it the app's environment by hand, runs a topology and a session there, and reads both records.

## rules

- 21: the test uses what a caller uses. Two assertions that two names were one object go: they named the path card 419 removes (C12), and what they guarded, that the session runs on the installed substrate, is asserted of every loaded module at the end of `_installed_probe`.

## done criteria

The test needs no `substrate_boundary.py`.

## notes

The imports stand inside the function because the file is also the program that the test starts, which sets `sys.path` first.

The file keeps its name: `app-tests-daemon` lists it and gives it its place.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
