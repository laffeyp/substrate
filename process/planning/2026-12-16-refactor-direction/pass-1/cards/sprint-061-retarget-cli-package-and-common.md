# Sprint 061 — `cli/__init__.py` and `cli/_common.py` leave `_support`

```yaml
---
id: 061
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the one import in `src/substrate/cli/__init__.py` and the one in `src/substrate/cli/_common.py` that name `substrate._support`, so they name `substrate.exceptions` and `substrate.event`. The property to check: neither file contains `_support`.

## prerequisites

- 001 (`substrate.exceptions`), 002 (`FAILURE_KINDS` in `substrate.event`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/cli/__init__.py` (47 lines)
- `src/substrate/cli/_common.py` (143 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- One line changes in each file.
- NOTE 16 in `cli/__init__.py`, the two comment lines at lines 5–6 from `# NOTE: what is the cli used for?` to `# become a much better more legible version of itself.`, stays word for word where it is, with `from __future__ import annotations` directly under it.
- The late import at the foot of `cli/__init__.py`, `from . import (  # noqa: E402, F401`, and its ten names stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/__init__.py`
- `src/substrate/cli/_common.py`

### Steps

1. In `src/substrate/cli/__init__.py`, change line 11. The import is relative and keeps its two dots.

   Old:

```python
from .._support.errors import CRCMismatchError, RecordGapError
```

   New:

```python
from ..exceptions import CRCMismatchError, RecordGapError
```

2. In `src/substrate/cli/_common.py`, change line 18. The import is absolute and stays absolute.

   Old:

```python
from substrate._support.kinds import FAILURE_KINDS
```

   New:

```python
from substrate.event import FAILURE_KINDS
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/cli/__init__.py src/substrate/cli/_common.py"` returns 0.
- `grep -c '^from ..exceptions import CRCMismatchError, RecordGapError$' src/substrate/cli/__init__.py` prints `1`.
- `grep -c '^from substrate.event import FAILURE_KINDS$' src/substrate/cli/_common.py` prints `1`.
- `grep -c '^# NOTE: what is the cli used for?' src/substrate/cli/__init__.py` prints `1`.
- `grep -c '^# become a much better more legible version of itself.$' src/substrate/cli/__init__.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.exceptions as x, substrate.event as e, substrate.cli as c, substrate.cli._common as k; assert c.CRCMismatchError is x.CRCMismatchError and c.RecordGapError is x.RecordGapError and k._FAILURE_KINDS is e.FAILURE_KINDS"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/__init__.py src/substrate/cli/_common.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/__init__.py src/substrate/cli/_common.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/cli/__init__.py src/substrate/cli/_common.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line/test_command_line.py tests/command_line/test_damaged_record.py tests/command_line/test_failure_surfacing.py tests/command_line/test_main_module.py -q`

## observation contract

- No record changes by design; the command line reads records and writes none of its own frames. The run records, the full suite and the project-wide gates (`scripts/check_string_loads.sh` among them) are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support`, NOTE 16 is unchanged, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `substrate.cli` is the top layer of the import contract; both new imports point at the bottom layer.
- NOTE 16 is the Architect's comment on the CLI; the plan carries it out in pass 4. This card changes the line five below it and nothing nearer.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
