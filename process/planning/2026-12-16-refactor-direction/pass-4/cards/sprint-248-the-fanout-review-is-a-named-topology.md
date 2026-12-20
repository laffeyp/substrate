---
id: 248
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 248 — the fan-out review is a named Topology

## scope

`examples/fanout_review/topology.py` is created with `class FanoutReview(Topology)`, which puts the changes under review on the record and includes the ready-made code review to judge them. `examples/fanout_review/__init__.py` names the class and its event.

## prerequisites

- 006 (creates the package `examples`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `process/planning/2026-12-16-refactor-direction/pass-4/CHUNKS.md`, "What holds in every group"
- `src/substrate/examples/fanout_review.py`
- `src/substrate/topologies/code_review/topology.py`
- `src/substrate/producer/input_producer.py`

## signal contract

### Emits

- no tag of the vocabulary; the Topology's own event is `ReviewSubject`, without its field `chars`; the others are those of `code_review_topology`

### Consumes

- the files under `context_files`

### Invariants

- `src/substrate/examples/fanout_review.py` and `src/substrate/topologies/code_review/` do not change.
- The module runs no program.

## artifact contract

### Files created

- `examples/fanout_review/__init__.py`
- `examples/fanout_review/topology.py`

### Files modified

- none

### Edits

**`examples/fanout_review/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The fan-out review example: a repository's changes, read by one reviewer for each role."""

from .topology import FanoutReview, ReviewSubject

__all__ = ["FanoutReview", "ReviewSubject"]
```

**`examples/fanout_review/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Topology that records the changes under review and has the code review judge them."""

from __future__ import annotations

from collections.abc import Mapping

from msgspec import Struct

from substrate import Initial, Topology, input_producer
from substrate.models.model_call import Responder
from substrate.topologies.code_review import code_review_topology


class ReviewSubject(Struct, frozen=True):
    ref: str
    content: str


SUBJECT = input_producer(ReviewSubject)


class FanoutReview(Topology):
    def __init__(
        self,
        subject: ReviewSubject,
        *,
        reviewers: Mapping[str, Responder],
        judge: Responder,
        quorum: int = 3,
        deterministic: bool = False,
    ) -> None:
        panel = code_review_topology(
            subject.content,
            responders=reviewers,
            judge=judge,
            roles=tuple(reviewers),
            quorum=min(quorum, len(reviewers)),
            deterministic=deterministic,
        )
        super().__init__(
            producers=(SUBJECT,),
            includes=(panel,),
            initial=(Initial(SUBJECT, subject), *panel.initial),
            termination=panel.termination,
        )
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.fanout_review import FanoutReview, ReviewSubject"`
- `sh -c '! grep -nE "as_fragment|subprocess|dataclass|\bAny\b" examples/fanout_review/topology.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/fanout_review` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/fanout_review` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/fanout_review` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/fanout_review` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 250 observes the Topology: the recorded subject, the critiques and the verdict.

## rules

- 11: the old function's `slow_roles` and `linger_seconds` are gone, because no example gives them a value; a slow model is a slow Responder.
- 12: `code_review_topology` is included; `input_producer` yields an event it is handed, which is all the old `subject` Producer did.
- 16: the roles are the keys of `reviewers` and are not given a second time; `chars` was the length of `content` and is gone.
- 18: the changes are handed in. The old function ran git while the Topology was built.

## done criteria

`FanoutReview(...)` builds around the code review, with the panel's start and end.

## notes

`includes=` does not take over `initial` or `termination`, so the class hands on both. The quorum is cut to the number of reviewers, as today, so a small panel still reaches a verdict.

The example has no `templates/`: its prompts are those of `code_review_topology`, which pass 5 moves.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 250.
- [x] Two files, one concept.
