---
id: 603
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 603 — the backend says what it holds

*Committed in substrate-ui.*

## scope

`backend/__init__.py` says in one sentence what the package is and lists its modules and folders. `backend/application_services/__init__.py`, which is empty, gives the two classes the rest of the backend takes from the folder. `owners.py` opens with a sentence.

## prerequisites

- 601, 602

## context_files

- `../standards/python-form.md`, rules 5 and 8
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Faces"
- `backend/__init__.py`, as card 601 leaves it
- `backend/application_services/owners.py`, `shutdown.py`
- `.importlinter`, the contract `daemon-layers`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `import backend` loads no module of the package.
- Each module is still reached by its own path.

## artifact contract

### Files created

- none

### Files modified

- `backend/__init__.py`, `backend/application_services/__init__.py`
- `backend/application_services/owners.py`, its docstring and the order of its imports

### Edits

1. **`backend/__init__.py`**, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The app's server: its listeners, its routes, the state they share, and its applications."""

__all__ = [
    "app_state",
    "application_services",
    "applications",
    "drivers",
    "exceptions",
    "exchange",
    "handler",
    "listeners",
    "paths",
    "process",
    "runs",
    "sessions",
    "text_forms",
    "trace",
    "waits",
    "workspace",
]
```

2. **`backend/application_services/__init__.py`**, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The program's shared owners, each built once, and the stop that ends their work at the quit."""

from backend.application_services.owners import ProgramOwners
from backend.application_services.shutdown import ProgramStop

__all__ = ["ProgramOwners", "ProgramStop"]
```

3. **`backend/application_services/owners.py`**, lines 1 to 21 of `c8944615`, as card 602 leaves them. Old:

```python
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from backend.applications.catalog import ApplicationCatalog
from backend.applications.one_shot_runs import OneShotRuns
from topologies.session.session_management.background_work import BackgroundWork
from topologies.session.model_drivers.cli_versions import CliVersions
from topologies.session.model_drivers.ollama_probe import OllamaProbe
from topologies.session.model_drivers.responders import Responders
from topologies.session.language_analysis.child_process import LanguageChildren
from topologies.session.language_analysis.views_cache import LanguageViews
from topologies.session.session_management.session_creation.from_manifest import SessionOpening
from topologies.session.session_records.catalog import RecordCatalog
from topologies.session.session_management.session_catalog.catalog import SessionCatalog
from topologies.session.session_management.session_catalog.manifest import SessionManifest
from topologies.session.session_management.state_folders import sessions_base
from backend.application_services.shutdown import ProgramStop
from topologies.session.session_management.sessions import Sessions
```

New:

```python
# Copyright (C) 2026 Peter Laffey
"""The owners of the program's shared work, each built once and handed what it needs."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from backend.application_services.shutdown import ProgramStop
from backend.applications.catalog import ApplicationCatalog
from backend.applications.one_shot_runs import OneShotRuns
from topologies.session.language_analysis.child_process import LanguageChildren
from topologies.session.language_analysis.views_cache import LanguageViews
from topologies.session.model_drivers.cli_versions import CliVersions
from topologies.session.model_drivers.ollama_probe import OllamaProbe
from topologies.session.model_drivers.responders import Responders
from topologies.session.session_management.background_work import BackgroundWork
from topologies.session.session_management.session_catalog.catalog import SessionCatalog
from topologies.session.session_management.session_catalog.manifest import SessionManifest
from topologies.session.session_management.session_creation.from_manifest import SessionOpening
from topologies.session.session_management.sessions import Sessions
from topologies.session.session_management.state_folders import sessions_base
from topologies.session.session_records.catalog import RecordCatalog
```

### Content assertions

- The face of the backend lists everything that stands in the folder and loads none of it:

```
uv run --project . python -c '
import sys
from pathlib import Path
import backend
folder = Path("backend")
modules = {path.stem for path in folder.glob("*.py")} | {path.parent.name for path in folder.glob("*/__init__.py")}
assert set(backend.__all__) == modules - {"__init__"}, (modules - {"__init__"}) ^ set(backend.__all__)
assert not [name for name in sys.modules if name.startswith("backend.")]
'
```

- `uv run --project . python -c 'from backend.application_services import ProgramOwners, ProgramStop'`
- `uv run --project . python -c 'from backend.application_services.shutdown import ProgramStop'`

### Command exit codes

- `uv run --project . ruff check backend` returns 0
- `uv run --project . ruff format --check backend` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D104,D400,E402,F401,N999 backend/__init__.py backend/application_services` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/__init__.py backend/application_services/__init__.py backend/application_services/owners.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/test_modules_import_alone.py tests/orchestration/session/test_session_owners.py tests/orchestration/stopping/test_program_stop.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_modules_import_alone.py` imports each module of the backend by itself, with the faces in place.

## rules

- 5: no `__init__.py` is empty. The modules of `backend/` stand in ten layers, so its face is a collection; the two of `application_services/` stand in one, so its face gives their names.
- 8: each file opens with one sentence.

## done criteria

Both faces state what their package holds.

## notes

`owners.py` imports `shutdown.py` by its own path, so the face can import both while it loads.

The faces of `drivers/`, `runs/`, `sessions/` and `workspace/` are in the cards of `writer-backend-b`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two faces and one docstring, one concept.
