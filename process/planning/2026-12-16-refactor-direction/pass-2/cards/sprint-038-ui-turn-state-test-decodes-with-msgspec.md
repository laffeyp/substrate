---
id: 038
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 038 — substrate-ui's turn-state test decodes frames with msgspec

## scope

In `../substrate-ui`, `tests/orchestration/session/test_turn_state_advance.py` makes an Event from a frame with `msgspec.convert(env, Event)`, in the four places that called `Event.from_envelope`.

## prerequisites

- 037 (removes `Event.from_envelope`), and every substrate card of this pass that the deck orders before this one

## where this card runs

This card changes one file in `../substrate-ui` and is built and committed in that worktree, on its branch `pass2`, after the substrate cards. From the root of the substrate worktree:

```sh
cd ../substrate-ui
git branch --show-current
git status --short
test -d node_modules || npm ci
bash scripts/install-local-substrate.sh
```

The second command prints `pass2` and the third prints nothing; otherwise stop. The last one installs the substrate of `../substrate` as it stands: substrate-ui runs on an installed copy, not on the source. The commit hook needs `node_modules`. Every command below runs in `../substrate-ui`.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1 and gate 6
- `WORKING_AGREEMENT.md`, "Build and verification commands"
- `tests/orchestration/session/test_turn_state_advance.py`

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

- `../substrate-ui/tests/orchestration/session/test_turn_state_advance.py`

### Edits

**`tests/orchestration/session/test_turn_state_advance.py`**, line 37. Old:

```python
import pytest

from substrate import (
```

New:

```python
import msgspec
import pytest

from substrate import (
```

**`tests/orchestration/session/test_turn_state_advance.py`**, line 161 before the edit above. Old:

```python
        state = advance(state, Event.from_envelope(env))
        phase_after_seq[int(env["seq"])] = state
```

New:

```python
        state = advance(state, msgspec.convert(env, Event))
        phase_after_seq[int(env["seq"])] = state
```

**`tests/orchestration/session/test_turn_state_advance.py`**, line 204. Old:

```python
        parked = advance(parked, Event.from_envelope(env))
```

New:

```python
        parked = advance(parked, msgspec.convert(env, Event))
```

**`tests/orchestration/session/test_turn_state_advance.py`**, line 210. Old:

```python
        ci = advance(ci, Event.from_envelope(env))
```

New:

```python
        ci = advance(ci, msgspec.convert(env, Event))
```

**`tests/orchestration/session/test_turn_state_advance.py`**, line 219. Old:

```python
            state = advance(state, Event.from_envelope(env))
            if env["kind"] == ModelReply.__name__:
```

New:

```python
            state = advance(state, msgspec.convert(env, Event))
            if env["kind"] == ModelReply.__name__:
```

### Content assertions

- `sh -c '! git grep -n "from_envelope" -- "*.py" ":(exclude)process" ":(exclude)_deprecated"'`
- `sh -c 'test "$(grep -c "msgspec.convert(env, Event)" tests/orchestration/session/test_turn_state_advance.py)" = 4'`

### Command exit codes

- `uv run --project . ruff check tests/orchestration/session/test_turn_state_advance.py` returns 0
- `uv run --project . ruff format --check tests/orchestration/session/test_turn_state_advance.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_turn_state_advance.py -q -p no:cacheprovider` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add tests/orchestration/session/test_turn_state_advance.py
git commit -m "pass 2, card 038: the turn-state test decodes frames with msgspec"
```

## observation contract

None; the card changes no behavior.

## rules

- 12: msgspec, already a dependency of substrate-ui, decodes the frame, `msgspec.convert(env, Event)`.

## done criteria

The test passes on the new substrate and names no removed method.

## notes

The payload of an Event made this way is the dict the frame holds, which is what `advance` reads in a running session. `Record.events` is not used in its place, because it gives lifecycle payloads as Structs.

Every frame of the two committed records the test reads has the six fields `msgspec.convert` asks for: 22 of 22 lines of `parked_session.record` and 44 of 44 of `ci_mode.record`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
