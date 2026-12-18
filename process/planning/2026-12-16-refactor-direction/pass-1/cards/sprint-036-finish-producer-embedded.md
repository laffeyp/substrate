# Sprint 036 — finish `producer/embedded.py`: its errors move to `producer/exceptions.py`

---
id: 036
status: pending
phase: 1
pass_kind: architecture
---

## scope

Create `src/substrate/producer/exceptions.py` with `EmbeddedRunFailed` and `InnerRootRequired`, moved from `src/substrate/producer/embedded.py`. `embedded.py` imports and re-exports them, takes its other imports from their homes, imports `logging` at its top, and opens with one sentence. The checkable property: each class is defined once, in `producer/exceptions.py`, under `SubstrateError`.

## prerequisites

- 004, 012, 013

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors" and "Docstrings"
- `src/substrate/producer/embedded.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `InnerRootRequired` is still a `ValueError`
- both names still import from `substrate.producer.embedded`
- `producer/__init__.py` does not import `embedded`, and `producer/exceptions.py` imports only the top `exceptions.py`; no cycle

## artifact contract

### Files created

- `src/substrate/producer/exceptions.py`

### Files modified

- `src/substrate/producer/embedded.py`

### Edits

Create `src/substrate/producer/exceptions.py`:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The errors only the Producer that embeds an inner run raises."""

from __future__ import annotations

from ..exceptions import SubstrateError


class EmbeddedRunFailed(SubstrateError):
    def __init__(self, message: str, *, inner_run_id: str, inner_root: str) -> None:
        super().__init__(message)
        self.inner_run_id = inner_run_id
        self.inner_root = inner_root


class InnerRootRequired(SubstrateError, ValueError):
    pass
```

The line numbers below are `src/substrate/producer/embedded.py` before this card.

Lines 3–42, old:

```python
"""Composition — an inner run inside a Producer, as against a sibling record linked by a
parent pointer (technical §20; kernel "composes with itself"; F-COMP-1..3; conformance check 7).

An embedded substrate is a Producer whose factory constructs an INNER `Runtime` at its own
record root and emits the inner run's events back onto the OUTER bus — but only the kinds
its ExportMap declares. It presents the ordinary Producer contract
`start(input) -> AsyncIterable[Event]`, so the outer runtime treats it like any Producer:
the translated outer-schema events it yields go through ordinary OUTER admission, and THAT
is the entire backpressure story (§20) — outer congestion slows the embedded Producer's
yields; the inner run proceeds untouched at its own root, throttled only at this export
point. There is no second backpressure path.

OPERATOR NOTE: because the inner run is NOT throttled by outer congestion, under sustained
outer backpressure with a fast inner Producer the INNER RECORD is the buffer and grows ON
DISK at the inner root (bounded by inner termination — the inner run finishes regardless of
how fast the outer side drains). A congested export point therefore manifests as inner-root
disk growth, not as inner stalling; size it for the inner run's full output, not the export
rate.

Rules (§20):
  - The boundary translator subscribes to EXACTLY the export-mapped inner kinds (an
    inner-side read of the inner record via the read-only follower). Per matching inner
    frame it builds the outer-schema event and yields it; the outer append cycle validates
    it at the outer boundary like any emission. PROVENANCE: the inner→outer link is at RUN
    granularity — the inner record root is recorded in the outer TriggerFired.resolved_input
    and an inner-run failure carries the inner run_id on substrate.ProducerFailed. §20 also
    asks for a PER-FRAME {inner_run_id, inner_seq} stamp "into producer metadata", but the
    locked wire ProducerRef is {kind,instance,parent} (no metadata slot) and an outer kind
    may not be substrate.*, so per-frame inner provenance has nowhere to ride on the current
    envelope — surfaced as P-COMPOSITION-INNER-PROVENANCE (proposals.json) for an Architect
    ruling + vocab bump; NOT stamped here.
  - Default export = the inner `substrate.RunFinalised` payload only (carrying the inner
    record root). Inner `substrate.*` control-plane events NEVER cross unless explicitly
    mapped; unmapped application kinds never cross.
  - Inner run failure surfaces as ONE `substrate.ProducerFailed` on the outer bus carrying
    the inner `run_id`; the inner record stays complete at its own root.
  - Nesting depth is unbounded (F-COMP-3) — but each level constructs its own
    Runtime/writer/admission-queue/log/root, so depth costs real RAM + tasks per level.
    Unbounded is a semantic guarantee, not a claim that depth is free.
"""
```

New:

```python
"""A Producer that runs an inner Runtime at its own record root and yields the exported events."""
```

Lines 50–76, old:

```python
import asyncio
from collections.abc import AsyncIterator, Callable, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any

from msgspec import Struct

from .._support.kinds import RUN_FINALISED, RUN_STARTED, RunStatus
from .._support.errors import SubstrateError
from ..record.live import LiveRecord
from .definition import Producer
from ..runtime.execution import Runtime
from ..topology.registration import Budget, Registrable

ExportRule = tuple[type, Callable[[dict[str, Any]], Any]]


class EmbeddedRunFailed(SubstrateError):
    def __init__(self, message: str, *, inner_run_id: str, inner_root: str) -> None:
        super().__init__(message)
        self.inner_run_id = inner_run_id
        self.inner_root = inner_root


def _default_transform(outer_type: type) -> Callable[[dict[str, Any]], Any]:
```

New:

```python
import asyncio
import logging
from collections.abc import AsyncIterator, Callable, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any

from msgspec import Struct

from ..event.kinds import RUN_FINALISED, RUN_STARTED
from ..record.live import LiveRecord
from ..runtime.execution import Runtime
from ..runtime.run_result import RunStatus
from ..topology.registration import Budget, Registrable
from .definition import Producer
from .exceptions import (
    EmbeddedRunFailed as EmbeddedRunFailed,
    InnerRootRequired as InnerRootRequired,
)

ExportRule = tuple[type, Callable[[dict[str, Any]], Any]]


def _default_transform(outer_type: type) -> Callable[[dict[str, Any]], Any]:
```

Lines 219–221, old:

```python
                    import logging

                    logging.getLogger(__name__).warning(
```

New:

```python
                    logging.getLogger(__name__).warning(
```

Lines 233–240, old:

```python
    return start


class InnerRootRequired(ValueError):
    pass


class EmbeddedInput(Struct, frozen=True):
```

New:

```python
    return start


class EmbeddedInput(Struct, frozen=True):
```

### Content assertions

- `sh -c 'test "$(grep -cE "^class (EmbeddedRunFailed|InnerRootRequired)\(SubstrateError" src/substrate/producer/exceptions.py)" = 2'` returns 0
- `sh -c '! grep -qE "_support|^class (EmbeddedRunFailed|InnerRootRequired)|^ +import " src/substrate/producer/embedded.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/exceptions.py src/substrate/producer/embedded.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/exceptions.py src/substrate/producer/embedded.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/producer/exceptions.py src/substrate/producer/embedded.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/producer/exceptions.py src/substrate/producer/embedded.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "producer/exceptions.py or producer/embedded.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/library/test_composition.py tests/kernel/test_to_registration.py tests/kernel/test_lifecycle_structs.py tests/test_public_api.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both files meet the form, each error has one definition, and the checks return 0.

## notes

The `# NOTE:` comment under the docstring stays. The two classes keep their names until pass 3; `ruff-form.toml` already exempts `producer/exceptions.py` from `N818`. `docs/api.md` says `InnerRootRequired` does not derive from `SubstrateError`; that stops being true here, and the closing cards change `docs/api.md`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
