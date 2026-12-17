# Sprint 049 — `embedded.py` at the package root

```yaml
---
id: 049
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `93d58d4c` as sprints 012, 018 and 043 leave it.

## scope

Move `src/substrate/producer/embedded.py` to `src/substrate/embedded.py`, with the Architect's NOTE it carries, and leave `src/substrate/producer/embedded.py` as a module that re-exports eight names. The property to check: every name `substrate.producer.embedded` exports is the same object as the name in `substrate.embedded`, and the old file defines no class and no function.

## prerequisites

- 012, 018, 043 (`producer/embedded.py` is the file those cards leave: a one-line description, NOTE 13, and the nine import lines quoted in step 2)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/producer/embedded.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/producer/embedded.py`

### Invariants

- `process/signals/current.json` is not modified.
- Only the nine import lines of step 2 change in the moved file. Line 3 (the description) and NOTE 13 (lines 5–8, four comment lines from `# NOTE: This seems like an idea that's also over complicated.` to `# much simpler.`, with `from __future__ import annotations` directly under them) are carried unchanged.
- `embedded.py` keeps `EmbeddedRunFailed as EmbeddedRunFailed` and `InnerRootRequired as InnerRootRequired`; the old path re-exports both through it.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/embedded.py`

### Files modified

- `src/substrate/producer/embedded.py`

### Steps

1. `git mv src/substrate/producer/embedded.py src/substrate/embedded.py`.
2. In `src/substrate/embedded.py`, replace the nine lines that import from the package. Each loses one dot; `.definition` becomes `.producer.definition`.

   Old:

```python
from ..event import RUN_FINALISED, RUN_STARTED, RunStatus
from ..exceptions import (
    EmbeddedRunFailed as EmbeddedRunFailed,
    InnerRootRequired as InnerRootRequired,
)
from ..record.live import LiveRecord
from .definition import Producer
from ..runtime.execution import Runtime
from ..topology.registration import Budget, Registrable
```

   New:

```python
from .event import RUN_FINALISED, RUN_STARTED, RunStatus
from .exceptions import (
    EmbeddedRunFailed as EmbeddedRunFailed,
    InnerRootRequired as InnerRootRequired,
)
from .record.live import LiveRecord
from .producer.definition import Producer
from .runtime.execution import Runtime
from .topology.registration import Budget, Registrable
```

   The file has no other import from the package; `import logging`, inside `start`, stays.
3. Create `src/substrate/producer/embedded.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.embedded` at its old path until the last importer has moved."""

from ..embedded import (
    Embedded,
    EmbeddedInput,
    EmbeddedRunFailed,
    EmbeddedSubstrate,
    ExportRule,
    InnerRootRequired,
    _inner_root_from_input,
    embedded_substrate,
)

__all__ = [
    "Embedded",
    "EmbeddedInput",
    "EmbeddedRunFailed",
    "EmbeddedSubstrate",
    "ExportRule",
    "InnerRootRequired",
    "_inner_root_from_input",
    "embedded_substrate",
]
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/embedded.py src/substrate/producer/embedded.py`.

### Content assertions

- `grep -c '^from .producer.definition import Producer$' src/substrate/embedded.py` prints `1`.
- `sh -c "! grep -qE '^from \.\.' src/substrate/embedded.py"` returns 0.
- `grep -c '^# NOTE: This seems like an idea' src/substrate/embedded.py` prints `1`; `grep -c '^# much simpler.$' src/substrate/embedded.py` prints `1`.
- `grep -c '^def embedded_substrate($' src/substrate/embedded.py` prints `1`.
- `sh -c "! grep -qE '^(class|def) |NOTE' src/substrate/producer/embedded.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.embedded as n, substrate.producer.embedded as o; assert len(o.__all__) == 8 and all(getattr(o, k) is getattr(n, k) for k in o.__all__); assert substrate.Embedded is n.Embedded and substrate.embedded_substrate is n.embedded_substrate and substrate.EmbeddedRunFailed is n.EmbeddedRunFailed"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python scripts/check_package_names.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/library/test_composition.py tests/kernel/test_to_registration.py tests/kernel/test_error_hierarchy.py tests/test_public_api.py tests/test_installed_public_examples.py -q`
- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design; a `RunStarted` manifest names a Producer by its `__qualname__`, which holds no module path.

## done criteria

`src/substrate/embedded.py` holds the embedded-run code under NOTE 13, `producer/embedded.py` re-exports the same eight objects, and every command above returns 0.

## notes

- Inventory instance P5; deck, Settled 10: the module imports `substrate.runtime.execution`, which imports `bus`, `trigger` and `topology`, all of which import the Producer module, so it cannot be folded into `producer/__init__.py`; "its module moves up a level" (plan, pass 1).
- No path collides: `src/substrate/` holds no `embedded.py` and no `embedded/` folder.
- The re-export lists the private `_inner_root_from_input` because `tests/library/test_composition.py:383-387` imports it from the old path, and `EmbeddedSubstrate` because line 13 of that test does. `ExportRule` is the module's one other public name.
- Four files outside the chunk import `substrate.producer.embedded` (`src/substrate/conformance/run_checks.py`, `src/substrate/examples/spec_references/codesynth.py`, `tests/kernel/test_to_registration.py`, `tests/library/test_composition.py`); they move in sprints 054–108. `src/substrate/__init__.py` moves in sprint 114.
- The import contracts do not name `substrate.embedded` yet; sprint 050 names it. Until then the contracts constrain only the modules they list, and no listed core module imports the new one.
- Conformance check 7 runs an embedded run; the conformance command is in the list for that reason. `tests/test_installed_public_examples.py` builds and installs the wheel, which must now carry `embedded.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
