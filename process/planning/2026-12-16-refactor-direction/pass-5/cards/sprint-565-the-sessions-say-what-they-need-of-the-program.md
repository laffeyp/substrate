---
id: 565
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 565 — the sessions say what they need of the program

*Committed in substrate-ui.*

## scope

`topologies/session/session_management/program_dependencies.py` declares a Protocol for the applications a session may start, with the one method it uses, and takes `ApplicationStarter`, which the tool that starts them declares already. It imports nothing of `launch`. `Sessions` in `sessions.py` builds its opening in a function and its boot scan in another.

## prerequisites

- 429, 453 (change what `sessions.py` imports from)
- 551

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Layers"
- `topologies/session/session_management/program_dependencies.py`, `sessions.py`
- `topologies/session/session_tools/run_topology.py`, `ApplicationStarter`
- `launch/catalog.py`, `ApplicationCatalog.specs`; `launch/one_shot_runs.py`, `OneShotRuns`
- `daemon/application_services/owners.py`, the one `SessionProgram`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `ProgramOwners` is a `SessionProgram` without a change.
- `Sessions` keeps its arguments, their defaults, its public fields and the order it builds them in.
- A boot scan that fails with `OSError` warns with the text of today.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_management/program_dependencies.py`
- `topologies/session/session_management/sessions.py`

### Edits

1. **`program_dependencies.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What the sessions need of the program that holds them, as Protocols."""

from __future__ import annotations

from typing import Any, Protocol

from topologies.session.model_drivers.ollama_probe import OllamaProbe
from topologies.session.model_drivers.responders import Responders
from topologies.session.session_management.background_work import BackgroundWork
from topologies.session.session_tools.run_topology import ApplicationStarter


class Applications(Protocol):
    def specs(self) -> dict[str, Any]: ...


class SessionProgram(Protocol):
    @property
    def responders(self) -> Responders: ...

    @property
    def ollama_probe(self) -> OllamaProbe: ...

    @property
    def background_work(self) -> BackgroundWork: ...

    @property
    def applications(self) -> Applications: ...

    @property
    def one_shot_runs(self) -> ApplicationStarter: ...
```

2. **`sessions.py`**, its docstring. Old:

```python
"""Build program owners once, then install the session owners for the selected store.
The dispatcher first uses the opening when a turn arrives, after construction is complete."""
```

New:

```python
"""`Sessions`: the owners of a program's sessions, each built once and given what it needs.

The dispatcher uses the opening when a turn arrives, after every owner is built."""
```

3. Its imports. Old:

```python
from topologies.session.session_management.ending import SessionEnding
from topologies.session.session_management.removal import SessionRemoval
```

New:

```python
from topologies.session.session_management.ending import SessionEnding
from topologies.session.session_management.program_dependencies import SessionProgram
from topologies.session.session_management.removal import SessionRemoval
```

and, below the imports, this goes with the two blank lines above it:

```python


from topologies.session.session_management.program_dependencies import SessionProgram
```

4. In `Sessions.__init__`. Old:

```python
        self.opening: SessionOpening | None = None
        if program is not None:
            self.opening = SessionOpening(
                responders=program.responders,
                ollama_probe=program.ollama_probe,
                tasks=program.background_work.tasks,
                runs=program.background_work.runs,
                applications=program.applications.specs,
                one_shot_runs=program.one_shot_runs,
                sessions=self,
            )
            session_topology_factory = functools.partial(topology_from_manifest, self.opening)
```

New:

```python
        self.opening = self._opening_for(program) if program is not None else None
        if self.opening is not None:
            session_topology_factory = functools.partial(topology_from_manifest, self.opening)
```

Old:

```python
        self.ending: SessionEnding = SessionEnding(
            self.catalog, self.interrupter, self.dispatcher, self.removal
        )
        self.base.mkdir(parents=True, exist_ok=True)
        if auto_boot:
            try:
                self.catalog.boot_scan()
            except OSError as exc:
                warnings.warn(
                    f"Sessions(base={self.base!r}): auto-boot scan failed "
                    f"({type(exc).__name__}: {exc}). The in-memory catalog is "
                    "empty; call `.catalog.boot_scan()` explicitly once the underlying "
                    "issue is resolved. Pass `auto_boot=False` to suppress this "
                    "path and take manual control of hydration timing.",
                    stacklevel=2,
                )

    def _record_root_of(
```

New:

```python
        self.ending = SessionEnding(
            self.catalog, self.interrupter, self.dispatcher, self.removal
        )
        self.base.mkdir(parents=True, exist_ok=True)
        if auto_boot:
            self._scan_at_boot()

    def _opening_for(self, program: SessionProgram) -> SessionOpening:
        return SessionOpening(
            responders=program.responders,
            ollama_probe=program.ollama_probe,
            tasks=program.background_work.tasks,
            runs=program.background_work.runs,
            applications=program.applications.specs,
            one_shot_runs=program.one_shot_runs,
            sessions=self,
        )

    def _scan_at_boot(self) -> None:
        try:
            self.catalog.boot_scan()
        except OSError as exc:
            warnings.warn(
                f"Sessions(base={self.base!r}): auto-boot scan failed "
                f"({type(exc).__name__}: {exc}). The in-memory catalog is "
                "empty; call `.catalog.boot_scan()` explicitly once the underlying "
                "issue is resolved. Pass `auto_boot=False` to suppress this "
                "path and take manual control of hydration timing.",
                stacklevel=3,
            )

    def _record_root_of(
```

5. `uv run --project . ruff format topologies/session/session_management`

### Content assertions

- `sh -c '! git grep -nP "^\s*(from|import) launch\b" -- topologies'`
- `grep -q "stacklevel=3" topologies/session/session_management/sessions.py`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_management` returns 0
- `uv run --project . ruff format --check topologies/session/session_management` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/session_management/program_dependencies.py topologies/session/session_management/sessions.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_management/program_dependencies.py topologies/session/session_management/sessions.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/test_modules_import_alone.py tests/orchestration/registry tests/orchestration/session/test_session_owners.py tests/orchestration/tools/test_list_tools.py tests/test_server_composition_111.py tests/test_server_applications_223.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. mypy checks `ProgramOwners` against the Protocol where `install_registry` hands it over, and fails if a method it names is missing.

## rules

- 9: `topologies` imports nothing of the applications above it.
- 11: the sessions know the methods they use and not the classes that have them.
- 14: the constructor names its two longer steps.

## done criteria

No module of `topologies/` imports `launch`.

## notes

The members are read-only properties: a Protocol with plain attributes asks for the very type, and `ApplicationCatalog` is more than an `Applications`.

The warning names the caller of `Sessions` as its place. It is raised one call deeper now, so its `stacklevel` is one more.

`backend` takes `launch` out of the sources of `session-below-daemon` when it moves the folder, as the form says.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two modules, one concept.
