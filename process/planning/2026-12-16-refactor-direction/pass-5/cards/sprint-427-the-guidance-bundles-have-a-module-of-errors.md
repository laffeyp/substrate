---
id: 427
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 427 — the guidance bundles have a module of errors

*Committed in substrate-ui.*

## scope

`topologies/session/prompt_assembly/guidance_bundles/exceptions.py` holds `BundleError`, its four kinds and `TemplateError`. `bundles.py` and `template.py` define none, and the route and the two tests that read them import them from there.

## prerequisites

- 419 (`daemon/sessions/routes_edit.py` imports `BundleNotFoundError` by its own name)
- 426 (changes `.importlinter` and `tests/orchestration/test_modules_import_alone.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Errors, internal code, tooling"
- `topologies/session/prompt_assembly/guidance_bundles/bundles.py`, `template.py`
- `daemon/sessions/routes_edit.py`, as card 419 leaves it
- `tests/orchestration/bundles/test_bundles.py`, `test_template_interpolation.py`
- `.importlinter`, every contract that names `guidance_bundles`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The six classes keep their names and bases, and every text stays.
- An unknown bundle in a `PATCH` still answers 400.

## artifact contract

### Files created

- `topologies/session/prompt_assembly/guidance_bundles/exceptions.py`

### Files modified

- `topologies/session/prompt_assembly/guidance_bundles/bundles.py`, `template.py`
- by the command: `daemon/sessions/routes_edit.py`, `tests/orchestration/bundles/test_bundles.py`, `test_template_interpolation.py`
- `.importlinter`, five places
- `tests/orchestration/test_modules_import_alone.py`, one line of its list
- `WORKING_AGREEMENT.md`, one row and a new one

### Edits

1. **`exceptions.py`** of the package, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The errors of a guidance bundle, and of the template a bundle is made from."""

from __future__ import annotations


class BundleError(Exception):
    pass


class BundleNotFoundError(BundleError):
    pass


class BundleShapeError(BundleError):
    pass


class BundleCycleError(BundleError):
    pass


class BundleChainTooDeepError(BundleError):
    pass


class TemplateError(Exception):
    pass
```

2. **`bundles.py`**, lines 28–48. Old:

```python
from topologies.session.prompt_assembly.resource_names import check_path_component


class BundleError(Exception):
    pass


class BundleNotFoundError(BundleError):
    pass


class BundleShapeError(BundleError):
    pass


class BundleCycleError(BundleError):
    pass


class BundleChainTooDeepError(BundleError):
    pass


_MAX_EXTENDS_DEPTH = 8
```

New:

```python
from topologies.session.prompt_assembly.guidance_bundles.exceptions import (
    BundleChainTooDeepError,
    BundleCycleError,
    BundleError,
    BundleNotFoundError,
    BundleShapeError,
)
from topologies.session.prompt_assembly.resource_names import check_path_component

_MAX_EXTENDS_DEPTH = 8
```

In `__all__`, the five lines go:

```python
    "BundleChainTooDeepError",
    "BundleCycleError",
    "BundleError",
    "BundleNotFoundError",
    "BundleShapeError",
```

3. **`template.py`**, lines 24–32. Old:

```python
import re
from typing import Any


class TemplateError(Exception):
    pass


_SLOT_PATTERN
```

New:

```python
import re
from typing import Any

from topologies.session.prompt_assembly.guidance_bundles.exceptions import TemplateError

_SLOT_PATTERN
```

Line 117. Old:

```python
__all__ = ["TemplateError", "parse_template_header", "render"]
```

New:

```python
__all__ = ["parse_template_header", "render"]
```

4. The readers:

```
perl -pi -e 's/\bguidance_bundles\.(?:bundles|template) import (?=(?:Bundle\w*|Template)Error\b)/guidance_bundles.exceptions import /' daemon/sessions/routes_edit.py tests/orchestration/bundles/test_bundles.py tests/orchestration/bundles/test_template_interpolation.py
uv run --project . ruff format topologies/session/prompt_assembly/guidance_bundles daemon/sessions/routes_edit.py tests/orchestration/bundles
```

5. **`.importlinter`**. In `session-layers`. Old:

```ini
	prompt_assembly.guidance_bundles.bundles : prompt_assembly.guidance_bundles.guidance_level :
```

New:

```ini
	prompt_assembly.guidance_bundles.bundles : prompt_assembly.guidance_bundles.exceptions : prompt_assembly.guidance_bundles.guidance_level :
```

In `members-topologies-session-prompt_assembly-guidance_bundles`. Old:

```ini
	bundles : guidance_level : template
```

New:

```ini
	bundles : exceptions : guidance_level : template
```

In the three contracts `preserved-layer-peers-12-0`, `-1` and `-2`, which name each module of the package:

```
perl -pi -e 's/^(\ttopologies\.session\.prompt_assembly\.guidance_bundles\.)bundles$/$1bundles\n$1exceptions/' .importlinter
```

6. **`tests/orchestration/test_modules_import_alone.py`**. Old:

```python
        "topologies.session.prompt_assembly.guidance_bundles.bundles",
```

New:

```python
        "topologies.session.prompt_assembly.guidance_bundles.bundles",
        "topologies.session.prompt_assembly.guidance_bundles.exceptions",
```

7. **`WORKING_AGREEMENT.md`**, the row of the wizard's interpolator. Old:

```
`render`, `parse_template_header`, `TemplateError` |
```

New:

```
`render`, `parse_template_header` |
```

Below that row, a new one:

```
| The errors of the guidance bundles: `BundleError` and its four, `BundleNotFoundError`, `BundleShapeError`, `BundleCycleError`, `BundleChainTooDeepError`, and `TemplateError` | `topologies/session/prompt_assembly/guidance_bundles/exceptions.py` | A bundle that is missing, ambiguous, its own ancestor or too deep, and a template the interpolator cannot read. Writes no state. |
```

### Content assertions

- `sh -c '! git grep -nP "guidance_bundles\.(bundles|template) import \w*Error" -- "*.py"'`
- `sh -c '! grep -nE "^class .*(Exception|Error)\)" topologies/session/prompt_assembly/guidance_bundles/bundles.py topologies/session/prompt_assembly/guidance_bundles/template.py'`
- `sh -c 'test "$(grep -c "guidance_bundles.exceptions" .importlinter)" -eq 4'`

### Command exit codes

- `uv run --project . ruff check topologies daemon tests/orchestration/bundles tests/orchestration/test_modules_import_alone.py` returns 0
- `uv run --project . ruff format --check topologies daemon tests/orchestration/bundles tests/orchestration/test_modules_import_alone.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400 topologies/session/prompt_assembly/guidance_bundles/exceptions.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/prompt_assembly/guidance_bundles/exceptions.py topologies/session/prompt_assembly/guidance_bundles/bundles.py topologies/session/prompt_assembly/guidance_bundles/template.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/bundles tests/orchestration/command_line/test_bundle_wizard.py tests/test_server_session_patch_bundle.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The tests raise each of the six but `BundleError` itself.

## rules

- 6: the package's errors stand in its errors module.
- 9: the module is in the layer of the two it leaves, and in each contract that names them.

## done criteria

`guidance_bundles/` defines its errors in `exceptions.py` and nowhere else.

## notes

The docstrings of `bundles.py` and `template.py` still tell of sprints and pieces, and their bodies wait: `session-prompts-and-drivers` has both files.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One home and its two old places, three readers by one command, one concept.
