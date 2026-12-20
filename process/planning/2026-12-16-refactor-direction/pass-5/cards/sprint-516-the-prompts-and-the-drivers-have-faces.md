---
id: 516
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 516 — the prompts, the drivers and the tools have faces

*Committed in substrate-ui.*

## scope

The six empty `__init__.py` of the group are filled. `model_drivers/`, `prompt_assembly/` and `session_tools/`, whose modules stand in more than one layer, list their modules. `child_session_delegation/`, `guidance_bundles/` and `model_skills/`, whose modules stand in one, import and list what code outside the folder uses.

## prerequisites

- 427 (adds `guidance_bundles/exceptions.py`)
- 454, 455 (the form of a face, and the rows of `WORKING_AGREEMENT.md` this card leaves alone)
- 501 (adds `model_drivers/driver.py`)

## context_files

- `../standards/python-form.md`, rule 5
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Faces"
- `.importlinter`, the contract `session-layers`
- the six `__init__.py`
- `tests/orchestration/test_modules_import_alone.py`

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

- `topologies/session/child_session_delegation/__init__.py`
- `topologies/session/model_drivers/__init__.py`
- `topologies/session/prompt_assembly/__init__.py`
- `topologies/session/prompt_assembly/guidance_bundles/__init__.py`
- `topologies/session/prompt_assembly/model_skills/__init__.py`
- `topologies/session/session_tools/__init__.py`
- `WORKING_AGREEMENT.md`, a new row

### Edits

Each of the six is empty.

1. **`topologies/session/child_session_delegation/__init__.py`**. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Hands a task of one session to another: the `delegate` tool and the slice of record it gives."""

from topologies.session.child_session_delegation.delegate_tool import (
    make_delegate,
    prefix_context_slice,
)

__all__ = ["make_delegate", "prefix_context_slice"]
```

2. **`topologies/session/model_drivers/__init__.py`**. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The models a session speaks to: the drivers and Ollama, how each is asked, and how it answers."""

__all__ = [
    "cli_catalog",
    "cli_versions",
    "context_window",
    "driver",
    "mcp_channel",
    "model_class",
    "ollama_probe",
    "responders",
    "response_execution",
    "roster",
]
```

3. **`topologies/session/prompt_assembly/__init__.py`**. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What a model is sent: the fragments a session opens with, its history, and the window it fits."""

__all__ = [
    "baseline",
    "continued_session",
    "fragments",
    "guidance_bundles",
    "history_window",
    "interrupt_fragment",
    "model_prompt",
    "model_skills",
    "notices",
    "resource_names",
    "roles",
    "session_prompt_producer",
]
```

4. **`topologies/session/prompt_assembly/guidance_bundles/__init__.py`**. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The guidance a session is given: the bundles, the levels that name them, and their templates."""

from topologies.session.prompt_assembly.guidance_bundles.bundles import (
    LEGACY_BUNDLE_NAMES,
    Bundle,
    bundles_index,
    load_bundle,
    resolve_extends,
)
from topologies.session.prompt_assembly.guidance_bundles.exceptions import (
    BundleChainTooDeepError,
    BundleCycleError,
    BundleError,
    BundleNotFoundError,
    BundleShapeError,
    TemplateError,
)
from topologies.session.prompt_assembly.guidance_bundles.guidance_level import (
    LEVEL_BUNDLES,
    GuidanceLevel,
    guidance_bundle,
)
from topologies.session.prompt_assembly.guidance_bundles.template import (
    parse_template_header,
    render,
)

__all__ = [
    "LEGACY_BUNDLE_NAMES",
    "LEVEL_BUNDLES",
    "Bundle",
    "BundleChainTooDeepError",
    "BundleCycleError",
    "BundleError",
    "BundleNotFoundError",
    "BundleShapeError",
    "GuidanceLevel",
    "TemplateError",
    "bundles_index",
    "guidance_bundle",
    "load_bundle",
    "parse_template_header",
    "render",
    "resolve_extends",
]
```

5. **`topologies/session/prompt_assembly/model_skills/__init__.py`**. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Skills, the guides a model reads when asked to: the tool and the Producer that give one."""

from topologies.session.prompt_assembly.model_skills.skills import (
    make_skill_tool,
    skill_fragment_producer_factory,
)

__all__ = ["make_skill_tool", "skill_fragment_producer_factory"]
```

6. **`topologies/session/session_tools/__init__.py`**. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tools a session's model may call: the set of each session, and the tools of this program."""

__all__ = ["assembly", "listings", "run_topology"]
```

7. **`WORKING_AGREEMENT.md`**, a new row above the row of a driver:

```
| The faces of the prompts, the drivers and the tools | `topologies/session/model_drivers/__init__.py`, `prompt_assembly/__init__.py` and `session_tools/__init__.py`, which list their modules; `child_session_delegation/__init__.py`, `prompt_assembly/guidance_bundles/__init__.py` and `prompt_assembly/model_skills/__init__.py`, which import what code outside them uses | The first three have modules in more than one layer of `session-layers`. The function `guidance_level` stays at its module, whose name it bears. Write no state. |
```

### Content assertions

- `sh -c '! find topologies/session/child_session_delegation topologies/session/model_drivers topologies/session/prompt_assembly topologies/session/session_tools -name "__init__.py" -size 0 | grep .'`
- A collection lists what stands beside it and imports nothing, and no face hides a module:

```
uv run --project . python - <<'PY'
import ast
from pathlib import Path

SESSION = Path("topologies/session")
PROMPTS = SESSION / "prompt_assembly"
COLLECTIONS = {SESSION / "model_drivers", PROMPTS, SESSION / "session_tools"}
FULL = {SESSION / "child_session_delegation", PROMPTS / "guidance_bundles", PROMPTS / "model_skills"}
for folder in COLLECTIONS | FULL:
    tree = ast.parse((folder / "__init__.py").read_text())
    assert ast.get_docstring(tree), folder
    (listed,) = [ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)]
    beside = {path.stem for path in folder.glob("*.py")} - {"__init__"}
    beside |= {path.parent.name for path in folder.glob("*/__init__.py")}
    imports = [node for node in tree.body if isinstance(node, ast.ImportFrom)]
    if folder in COLLECTIONS:
        assert set(listed) == beside and not imports, folder
    else:
        assert not set(listed) & beside and imports, folder
PY
```

### Command exit codes

- `uv run --project . ruff check topologies` returns 0
- `uv run --project . ruff format --check topologies` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D104,D400,F401 topologies/session/child_session_delegation/__init__.py topologies/session/model_drivers/__init__.py topologies/session/prompt_assembly/__init__.py topologies/session/prompt_assembly/guidance_bundles/__init__.py topologies/session/prompt_assembly/model_skills/__init__.py topologies/session/session_tools/__init__.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/child_session_delegation/__init__.py topologies/session/model_drivers/__init__.py topologies/session/prompt_assembly/__init__.py topologies/session/prompt_assembly/guidance_bundles/__init__.py topologies/session/prompt_assembly/model_skills/__init__.py topologies/session/session_tools/__init__.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/test_modules_import_alone.py tests/orchestration/bundles tests/orchestration/skills tests/orchestration/delegation tests/orchestration/command_line/test_bundle_wizard.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_modules_import_alone.py` imports each module with nothing of the program loaded.

## rules

- 5: each package states its public names, and none is exported under the name of one of its modules.
- 9: a folder of several layers loads none of its modules, so a lower one cannot load a higher.

## done criteria

No `__init__.py` of the group is empty.

## notes

`bundles.py` finds the shipped bundles through its own package while it loads, which a full face now makes happen inside the package's own import. A probe with a package of two files typed for it showed that `importlib.resources.files` allows that, on Python 3.14.

Cards 551 to 553 quote the two rows of the agreement that cards 454 and 455 write. This card adds a row of its own, so those quotes hold.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Six files that held nothing, one concept.
