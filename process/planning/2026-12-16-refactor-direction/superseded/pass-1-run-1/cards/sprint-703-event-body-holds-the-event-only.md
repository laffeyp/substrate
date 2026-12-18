# Sprint 703 — `event/_event.py` holds the Event only

```yaml
---
id: 703
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove (second half of the moves in cards 701 and 702). Written against substrate `61e620a5` as cards 700–702 leave it.

## scope

Remove from `src/substrate/event/_event.py` the copies of `Subscription` and of the kind vocabulary that cards 701 and 702 moved, drop the two `enum` imports only the vocabulary used, and replace the module docstring with one sentence that says what the file now holds. The property to check: `_event.py` defines `ProducerRef`, `BlobRef`, `Event` and `build_envelope` and nothing else public, and `substrate.event` serves the same 27 names.

## prerequisites

- 700 (`event/_event.py` exists, text as at `61e620a5`)
- 701, 702 (`event/__init__.py` imports nothing from `._event` but `BlobRef`, `Event`, `ProducerRef`, `build_envelope`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/event/_event.py`
- `src/substrate/event/__init__.py` (read only, to confirm the prerequisite)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/event/_event.py`

### Invariants

- `process/signals/current.json` is not modified.
- `ProducerRef`, `BlobRef`, `Event` (with the NOTE above `from_envelope`) and `build_envelope` are not changed.
- Only `_event.py` changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/event/_event.py`

### Steps

Work from the bottom of the file up, so the line numbers stay those of the file as card 700 leaves it (the text of `61e620a5`'s `event.py`).

1. Delete lines 89–163: the two blank lines after the `    }` that closes `build_envelope` (line 88), and everything after them, from `VOCAB_VERSION = "0.8"` (line 91) to `        return self in (RunPhase.FINALISED, RunPhase.FAILED)` (line 163). This is the block card 702 copied to `_kind_vocabulary.py`, quoted in full in that card. The file then ends with the line `    }` and a newline.
2. Delete the `Subscription` class and its NOTE comment.

   Old:

```python
            payload=envelope.get("payload"),
        )


# NOTE: It is not yet clear what this abstraction is for... there is not concept of "subscription"
# in the Topology design... this may be a stray concept we need to clean up eventually.
class Subscription(Struct, frozen=True):
    kinds: frozenset[str] = frozenset()
    producers: frozenset[str] = frozenset()

    def is_empty(self) -> bool:
        return not self.kinds and not self.producers

    def matches(self, event: Event) -> bool:
        if event.kind in self.kinds:
            return True
        p = event.producer
        return p is not None and (p.kind in self.producers or p.instance in self.producers)


def build_envelope(
```

   New:

```python
            payload=envelope.get("payload"),
        )


def build_envelope(
```

3. Replace the docstring and drop the `enum` imports.

   Old:

```python
"""The Event and the types stored with it, and the names of the reserved lifecycle kinds."""

from __future__ import annotations

import enum as _enum
from enum import StrEnum
from typing import Any
```

   New:

```python
"""The Event, the producer and blob references stored with it, and the envelope dict."""

from __future__ import annotations

from typing import Any
```

### Content assertions

- `sh -c "! grep -qE 'Subscription|VOCAB_VERSION|RunPhase|StrEnum|_enum' src/substrate/event/_event.py"` returns 0.
- `tail -n 1 src/substrate/event/_event.py` prints `    }`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.event as e, substrate.event._event as b; assert {n for n in vars(b) if not n.startswith('_') and n not in ('annotations', 'Any', 'Struct')} == {'ProducerRef', 'BlobRef', 'Event', 'build_envelope'}; assert len(e.__all__) == 27 and all(hasattr(e, n) for n in e.__all__); assert e.Event is b.Event"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/_event.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/_event.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/event/_event.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- No record changes by design. Conformance and the run records run at the pass close (checklist G).

## done criteria

`event/_event.py` holds the Event and what is stored with it, each other concern of the part has its own private module, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Event. After this card the Event part is `__init__.py`, `_event.py`, `_subscription.py`, `_kind_vocabulary.py`.
- The two NOTE comments of `event.py` now sit in `_event.py` (envelope) and `_subscription.py` (Subscription), beside the code they are about.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
