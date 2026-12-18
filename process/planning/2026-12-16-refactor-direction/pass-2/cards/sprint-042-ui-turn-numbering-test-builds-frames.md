---
id: 042
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 042 — substrate-ui's turn-numbering test builds its frames with the helper

## scope

In `../substrate-ui`, `tests/orchestration/session/test_session_turn_numbering.py` writes its record with `build_frame`, not with dicts given to `frame`.

## prerequisites

- 041 (creates `tests/orchestration/support/record_frames.py`; the commit before this one in that worktree)

## where this card runs

This card changes one file in `../substrate-ui` and is built and committed in that worktree, on its branch `pass2`, after the substrate cards. From the root of the substrate worktree:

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
- `tests/orchestration/support/record_frames.py`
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

- none

### Files modified

- `../substrate-ui/tests/orchestration/session/test_session_turn_numbering.py`

### Edits

**`tests/orchestration/session/test_session_turn_numbering.py`**, lines 17–24. Old:

```python
from substrate.testing_support.assertions import frame
from substrate import read_record
from substrate.models.deterministic_responder import DeterministicResponder
from topologies.session.events import SessionEndRequested
from topologies.session.events import UserMessage
from topologies.session.session_management.session_catalog import record_status
from topologies.session.session_vocabulary.kinds import CONTINUED_SLASH_SOURCE
from support.registry_build import build_registry, run_turn
```

New:

```python
from substrate import read_record
from substrate.models.deterministic_responder import DeterministicResponder
from topologies.session.events import SessionEndRequested
from topologies.session.events import UserMessage
from topologies.session.session_management.session_catalog import record_status
from topologies.session.session_vocabulary.kinds import CONTINUED_SLASH_SOURCE
from support.record_frames import build_frame
from support.registry_build import build_registry, run_turn
```

**`tests/orchestration/session/test_session_turn_numbering.py`**, lines 62–72. Old:

```python
    envelopes = [
        {
            "seq": seq,
            "kind": UserMessage.__name__,
            "payload": {"text": "q", "turn_index": index, "slash_source": source},
        }
        for seq, (index, source) in enumerate(
            [(-2, CONTINUED_SLASH_SOURCE), (-1, CONTINUED_SLASH_SOURCE), (0, "user"), (2, "user")]
        )
    ]
    (root / "events-000001.jsonl").write_bytes(b"".join(frame(e) for e in envelopes))
```

New:

```python
    turns = [(-2, CONTINUED_SLASH_SOURCE), (-1, CONTINUED_SLASH_SOURCE), (0, "user"), (2, "user")]
    frames = [
        build_frame(
            seq,
            UserMessage.__name__,
            {"text": "q", "turn_index": index, "slash_source": source},
        )
        for seq, (index, source) in enumerate(turns)
    ]
    (root / "events-000001.jsonl").write_bytes(b"".join(frames))
```

### Content assertions

- `sh -c '! grep -n "assertions import\|envelopes" tests/orchestration/session/test_session_turn_numbering.py'`

### Command exit codes

- `uv run --project . ruff check tests/orchestration/session/test_session_turn_numbering.py` returns 0
- `uv run --project . ruff format --check tests/orchestration/session/test_session_turn_numbering.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_session_turn_numbering.py -q -p no:cacheprovider` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add tests/orchestration/session/test_session_turn_numbering.py
git commit -m "pass 2, card 042: the turn-numbering test builds its frames with the helper"
```

## observation contract

None; the card changes no behavior.

## rules

- 12: the test uses the helper card 041 made, `build_frame(`.

## done criteria

The test passes on the new substrate and builds no envelope dict.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
