---
id: 041
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 041 — substrate-ui's tests build a frame in one helper

## scope

In `../substrate-ui`, `tests/orchestration/support/record_frames.py` gives `build_frame`, which builds an `Event` and frames it. `tests/orchestration/registry/test_lazy_turn_index.py` writes its record with it.

## prerequisites

- 031 (makes `frame` take an Event alone), 040 (removes the old import path), and every substrate card of this pass that the deck orders before this one
- 038 (the commit before this one in that worktree)

## where this card runs

This card changes files in `../substrate-ui` only and is built and committed in that worktree, on its branch `pass2`, after the substrate cards. From the root of the substrate worktree:

```sh
cd ../substrate-ui
git branch --show-current
git status --short
bash scripts/install-local-substrate.sh
```

The second command prints `pass2` and the third prints nothing; otherwise stop. Every command below runs in `../substrate-ui`.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1 and gate 6
- `WORKING_AGREEMENT.md`, "Build and verification commands"
- `tests/orchestration/registry/test_lazy_turn_index.py`
- `tests/orchestration/registry/test_boot_scan_restart.py`
- `tests/orchestration/session/test_session_turn_numbering.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No assertion changes, and no file outside `tests/` changes.

## artifact contract

### Files created

- `../substrate-ui/tests/orchestration/support/record_frames.py`

### Files modified

- `../substrate-ui/tests/orchestration/registry/test_lazy_turn_index.py`

### Edits

**`tests/orchestration/support/record_frames.py`**, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Builds one frame of a run record, for a test that writes a record without a run."""

from __future__ import annotations

from substrate import Event
from substrate.record.framing import frame


def build_frame(seq: int, kind: str, payload: dict[str, object]) -> bytes:
    event = Event(seq=seq, kind=kind, schema=f"{kind}@1", producer=None, t=0.0, payload=payload)
    return frame(event)
```

**`tests/orchestration/registry/test_lazy_turn_index.py`**, lines 52–54. Old:

```python
    from substrate import BLOB_THRESHOLD_BYTES, BlobStore
    from substrate.testing_support.assertions import frame
    from topologies.session.events import UserMessage
```

New:

```python
    from substrate import BLOB_THRESHOLD_BYTES, BlobStore
    from support.record_frames import build_frame
    from topologies.session.events import UserMessage
```

**`tests/orchestration/registry/test_lazy_turn_index.py`**, lines 62–75. Old:

```python
    envelopes = [
        {"seq": 0, "kind": UserMessage.__name__, "payload": {"text": "q", "turn_index": 0}},
        {
            "seq": 1,
            "kind": UserMessage.__name__,
            "payload": {"$blob": user_ref.sha256, "bytes": user_ref.bytes},
        },
        {
            "seq": 2,
            "kind": "PromptComposed",
            "payload": {"$blob": composed_ref.sha256, "bytes": composed_ref.bytes},
        },
    ]
    (root / "events-000001.jsonl").write_bytes(b"".join(frame(e) for e in envelopes))
```

New:

```python
    frames = [
        build_frame(0, UserMessage.__name__, {"text": "q", "turn_index": 0}),
        build_frame(
            1,
            UserMessage.__name__,
            {"$blob": user_ref.sha256, "bytes": user_ref.bytes},
        ),
        build_frame(
            2,
            "PromptComposed",
            {"$blob": composed_ref.sha256, "bytes": composed_ref.bytes},
        ),
    ]
    (root / "events-000001.jsonl").write_bytes(b"".join(frames))
```

### Content assertions

- `sh -c '! grep -n "testing_support\|envelopes" tests/orchestration/registry/test_lazy_turn_index.py'`

### Command exit codes

- `uv run --project . ruff check tests/orchestration/support/record_frames.py tests/orchestration/registry/test_lazy_turn_index.py` returns 0
- `uv run --project . ruff format --check tests/orchestration/support/record_frames.py tests/orchestration/registry/test_lazy_turn_index.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/registry/test_lazy_turn_index.py -q -p no:cacheprovider` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add tests/orchestration/support/record_frames.py tests/orchestration/registry/test_lazy_turn_index.py
git commit -m "pass 2, card 041: one helper builds the frames tests write"
```

## observation contract

None; the card changes no behavior.

## rules

- 12: three tests that wrote a frame by hand use one function, `def build_frame(`, and the library's `frame`.
- 16: the helper builds the real type, `Event(…)`.

## done criteria

The test passes on the new substrate and builds no envelope dict.

## notes

The old frames had no `schema`, `producer` or `t`; the new ones have all six fields, as every record has. The test reads `payload`, `kind` and the blobs, so no assertion changes. The test's imports inside the function stay where they are. Cards 042 and 039 move the other two tests to the helper.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
