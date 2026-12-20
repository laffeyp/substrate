---
id: 552
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 552 — the names, the lineage and the workspace state what is public

*Committed in substrate-ui.*

## scope

The faces of `topologies/session/session_vocabulary/`, `session_records/run_lineage/` and `workspace_access/`, whose modules each stand in one layer, import and list what code outside the folder uses.

## prerequisites

- 425 (`session_vocabulary/refusals.py` is gone)
- 430 (adds `workspace_access/exceptions.py`)
- 455 (writes the row of the faces in `WORKING_AGREEMENT.md`)
- 551 (the folders around them load nothing)

## context_files

- `../standards/python-form.md`, rule 5
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Faces"
- `topologies/session/session_vocabulary/controls.py`, `kinds.py`, `prompt_sources.py`
- `topologies/session/session_records/run_lineage/parent_links.py`, `run_record.py`, `run_sequence.py`
- `topologies/session/workspace_access/exceptions.py`, `folder.py`, `git_rules.py`, `recent_workspaces.py`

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

- `topologies/session/session_vocabulary/__init__.py`
- `topologies/session/session_records/run_lineage/__init__.py`
- `topologies/session/workspace_access/__init__.py`
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`topologies/session/session_vocabulary/__init__.py`**, which is empty. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The closed sets of names a session uses: its controls, its kinds and its prompt sources."""

from topologies.session.session_vocabulary.controls import (
    CONTROL_DEFAULTS,
    HANDOFF_DEFAULT,
    HANDOFF_TEXTS,
    HANDOFF_TOOLS,
    LANGUAGE_INTENTS,
    LENGTH_DEFAULT,
    LENGTH_TEXTS,
    SESSION_CHANGE_FIELDS,
    TONE_DEFAULT,
    TONE_TEXTS,
    Control,
    HandoffPosition,
    LengthPosition,
    TonePosition,
)
from topologies.session.session_vocabulary.kinds import (
    COMPACTION_REASON_WINDOW_EXCEEDED,
    COMPACTION_ROLLING_WINDOW,
    COMPACTION_TOOL_OUTPUT_CLEARED,
    CONTINUED_SLASH_SOURCE,
    DELEGATE_SLASH_SOURCE,
    DRIVER_SLASH_SOURCE,
    END_ON_EXIT_SENTINEL,
    PROMPT_STRATEGY_MODEL_INPUT,
    RUN_SLASH_SOURCE,
    SKILL_SLASH_PREFIX,
    SUBSTRATE_LAUNCH_VARS,
    SUBSTRATE_MCP_SERVER,
    TOOL_NAME_BUILD,
    TOOL_NAME_DELEGATE,
    TOOL_NAME_REVIEW,
    TOOL_NAME_RUN,
    LanguagePairing,
    LanguageStream,
    ParkReason,
    ReturnReason,
    RunOutcome,
    RunRole,
    SessionEndReason,
    SessionProducerKind,
    SessionTriggerId,
    SessionWarningKind,
    StopReason,
    ToolMode,
)
from topologies.session.session_vocabulary.prompt_sources import (
    CACHE_LAYOUT_SOURCES,
    SESSION_OPEN_SOURCES,
    SYSTEM_SOURCES,
    TURN_SCOPED_SOURCES,
    PromptSource,
    parse_prompt_source,
)

__all__ = [
    "CACHE_LAYOUT_SOURCES",
    "COMPACTION_REASON_WINDOW_EXCEEDED",
    "COMPACTION_ROLLING_WINDOW",
    "COMPACTION_TOOL_OUTPUT_CLEARED",
    "CONTINUED_SLASH_SOURCE",
    "CONTROL_DEFAULTS",
    "DELEGATE_SLASH_SOURCE",
    "DRIVER_SLASH_SOURCE",
    "END_ON_EXIT_SENTINEL",
    "HANDOFF_DEFAULT",
    "HANDOFF_TEXTS",
    "HANDOFF_TOOLS",
    "LANGUAGE_INTENTS",
    "LENGTH_DEFAULT",
    "LENGTH_TEXTS",
    "PROMPT_STRATEGY_MODEL_INPUT",
    "RUN_SLASH_SOURCE",
    "SESSION_CHANGE_FIELDS",
    "SESSION_OPEN_SOURCES",
    "SKILL_SLASH_PREFIX",
    "SUBSTRATE_LAUNCH_VARS",
    "SUBSTRATE_MCP_SERVER",
    "SYSTEM_SOURCES",
    "TONE_DEFAULT",
    "TONE_TEXTS",
    "TOOL_NAME_BUILD",
    "TOOL_NAME_DELEGATE",
    "TOOL_NAME_REVIEW",
    "TOOL_NAME_RUN",
    "TURN_SCOPED_SOURCES",
    "Control",
    "HandoffPosition",
    "LanguagePairing",
    "LanguageStream",
    "LengthPosition",
    "ParkReason",
    "PromptSource",
    "ReturnReason",
    "RunOutcome",
    "RunRole",
    "SessionEndReason",
    "SessionProducerKind",
    "SessionTriggerId",
    "SessionWarningKind",
    "StopReason",
    "TonePosition",
    "ToolMode",
    "parse_prompt_source",
]
```

2. **`topologies/session/session_records/run_lineage/__init__.py`**, which is empty. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""How run records stand to each other: which run started which, and the runs of one record."""

from topologies.session.session_records.run_lineage.parent_links import (
    HasRunRecord,
    ancestors,
    descendants,
    list_children,
    tree_size,
)
from topologies.session.session_records.run_lineage.run_record import ParentLink, RunRecord
from topologies.session.session_records.run_lineage.run_sequence import last_run_finalised

__all__ = [
    "HasRunRecord",
    "ParentLink",
    "RunRecord",
    "ancestors",
    "descendants",
    "last_run_finalised",
    "list_children",
    "tree_size",
]
```

3. **`topologies/session/workspace_access/__init__.py`**, which is empty. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The folder a session works in: its path, its git repository, and the folders used lately."""

from topologies.session.workspace_access.exceptions import WorkspaceEscapeError
from topologies.session.workspace_access.folder import (
    resolve_workspace_argument,
    workspace_target,
)
from topologies.session.workspace_access.git_rules import (
    ensure_repository,
    make_detached_worktree,
    make_worktree,
    session_worktree_diff,
)
from topologies.session.workspace_access.recent_workspaces import (
    canonical_workspace,
    is_per_session_sandbox,
    remember_workspace,
)

__all__ = [
    "WorkspaceEscapeError",
    "canonical_workspace",
    "ensure_repository",
    "is_per_session_sandbox",
    "make_detached_worktree",
    "make_worktree",
    "remember_workspace",
    "resolve_workspace_argument",
    "session_worktree_diff",
    "workspace_target",
]
```

4. **`WORKING_AGREEMENT.md`**, the row of the faces, as card 455 leaves it. Old:

```
| `topologies/session/__init__.py`; the faces of `producers/`, `triggers/` and `views/` beside it |
```

New:

```
| `topologies/session/__init__.py`; the faces of `producers/`, `session_vocabulary/`, `triggers/`, `views/` and `workspace_access/` beside it, and of `session_records/run_lineage/` |
```

### Content assertions

- Each name is listed once, and none is that of a module of its folder:

```
uv run --project . python - <<'PY'
import importlib
from pathlib import Path

for name in ("session_vocabulary", "session_records.run_lineage", "workspace_access"):
    face = importlib.import_module(f"topologies.session.{name}")
    modules = {path.stem for path in Path(face.__file__).parent.glob("*.py")}
    assert len(face.__all__) == len(set(face.__all__)), name
    assert not modules & set(face.__all__), name
    assert all(hasattr(face, public) for public in face.__all__), name
PY
```

### Command exit codes

- `uv run --project . ruff check topologies` returns 0
- `uv run --project . ruff format --check topologies` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D104,D400,F401 topologies/session/session_vocabulary/__init__.py topologies/session/session_records/run_lineage/__init__.py topologies/session/workspace_access/__init__.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_vocabulary/__init__.py topologies/session/session_records/run_lineage/__init__.py topologies/session/workspace_access/__init__.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/test_modules_import_alone.py tests/orchestration/runs tests/orchestration/workspace tests/test_workspace_temp_paths_093c.py tests/orchestration/session/test_kind_names.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_modules_import_alone.py` imports each module with nothing of the program loaded, so it fails for a face that makes a cycle.

## rules

- 5: each package states its public names. `recent_workspaces()` bears the name of its module, so the face leaves it out and it stays at its module path.
- 9: a face adds no import between modules of two layers.

## done criteria

None of the three files is empty.

## notes

What only the tests use is left out (rule 11): `LEGACY_SESSION_END_REASONS`, `RUN_SESSION_TRIGGER_IDS`, `SESSION_PRODUCER_KINDS`, `SESSION_TRIGGER_IDS`, `PROMPT_SOURCES`, `is_prompt_source` and `worktree_diff`. `ParkReason`, `is_per_session_sandbox` and the functions of the lineage are the interface of their folders. Inside the session an importer names the module that owns the name, as the agreement says.

`session_vocabulary.controls` takes `Direction` from the text measures, so the face of the names loads them. They import nothing of the session, and a contract holds that.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Three files that held nothing, one concept.
