---
id: 553
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 553 — the catalog and the opening state their public names

*Committed in substrate-ui.*

## scope

The faces of `topologies/session/session_management/session_catalog/` and `session_creation/`, whose modules each stand in one layer, import and list what code outside the folder uses. With this card no `__init__.py` of the session's records, names, management and language is empty.

## prerequisites

- 428 (adds `session_catalog/exceptions.py`)
- 453 (leaves `from_manifest.py`)
- 552 (changes the same row; its faces are loaded by these)

## context_files

- `../standards/python-form.md`, rule 5
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Faces"
- the modules of `topologies/session/session_management/session_catalog/` and `session_creation/`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every module of the program still imports alone.
- Importers keep the module paths they use.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_management/session_catalog/__init__.py`
- `topologies/session/session_management/session_creation/__init__.py`
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`topologies/session/session_management/session_catalog/__init__.py`**, which is empty. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The catalog of sessions: each one's manifest, its name, its status and what may change."""

from topologies.session.session_management.session_catalog.catalog import SessionCatalog
from topologies.session.session_management.session_catalog.end_callbacks import EndCallbacks
from topologies.session.session_management.session_catalog.exceptions import NameCollisionError
from topologies.session.session_management.session_catalog.manifest import (
    SessionManifest,
    SessionStatus,
    WorkspaceShape,
)
from topologies.session.session_management.session_catalog.manifest_edits import ManifestEdits
from topologies.session.session_management.session_catalog.name_index import NameIndex
from topologies.session.session_management.session_catalog.record_status import (
    next_turn_index_from_record,
    record_state,
    scan_record_status,
)
from topologies.session.session_management.session_catalog.status_buckets import (
    STATUS_ORDER,
    by_workspace,
    sessions_by_status,
)

__all__ = [
    "STATUS_ORDER",
    "EndCallbacks",
    "ManifestEdits",
    "NameCollisionError",
    "NameIndex",
    "SessionCatalog",
    "SessionManifest",
    "SessionStatus",
    "WorkspaceShape",
    "by_workspace",
    "next_turn_index_from_record",
    "record_state",
    "scan_record_status",
    "sessions_by_status",
]
```

2. **`topologies/session/session_management/session_creation/__init__.py`**, which is empty. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""How a session is opened: from its manifest, or as the continuation of another program's."""

from topologies.session.session_management.session_creation.claude_code_transcript import (
    claude_code_continuation,
)
from topologies.session.session_management.session_creation.from_manifest import (
    SessionOpening,
    SessionOwners,
    topology_from_manifest,
)

__all__ = [
    "SessionOpening",
    "SessionOwners",
    "claude_code_continuation",
    "topology_from_manifest",
]
```

3. **`WORKING_AGREEMENT.md`**, the row of the faces, as card 552 leaves it. Old:

```
beside it, and of `session_records/run_lineage/` |
```

New:

```
beside it, and of `session_records/run_lineage/`, `session_management/session_catalog/` and `session_management/session_creation/` |
```

### Content assertions

- `sh -c '! find topologies/session/language_analysis topologies/session/session_management topologies/session/session_records topologies/session/session_vocabulary topologies/session/workspace_access -name "__init__.py" -size 0 | grep .'`
- Each name is listed once, and none is that of a module of its folder:

```
uv run --project . python - <<'PY'
import importlib
from pathlib import Path

for name in ("session_catalog", "session_creation"):
    face = importlib.import_module(f"topologies.session.session_management.{name}")
    modules = {path.stem for path in Path(face.__file__).parent.glob("*.py")}
    assert len(face.__all__) == len(set(face.__all__)), name
    assert not modules & set(face.__all__), name
    assert all(hasattr(face, public) for public in face.__all__), name
PY
```

### Command exit codes

- `uv run --project . ruff check topologies` returns 0
- `uv run --project . ruff format --check topologies` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D104,D400,F401 topologies/session/session_management/session_catalog/__init__.py topologies/session/session_management/session_creation/__init__.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_management/session_catalog/__init__.py topologies/session/session_management/session_creation/__init__.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `uv run --project . python -m pytest tests/orchestration/test_modules_import_alone.py tests/orchestration/registry tests/orchestration/opening -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_modules_import_alone.py` fails for a face that makes a cycle.

## rules

- 5: each package states its public names, and its errors with them.
- 11: the dict form of a manifest, its file and the lock file of the names are known to the folder and its tests, and stay out of the face.

## done criteria

Neither file is empty, and the five folders of the group hold no empty face.

## notes

The order the modules load in was scanned without running them; the deck gives the scan and its control.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files that held nothing, one concept.
