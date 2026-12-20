---
id: 566
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 566 — an end says how it came out in one place

*Committed in substrate-ui.*

## scope

`SessionEnding.end_with_descendants` in `topologies/session/session_management/ending.py` ends the descendants and then the session; what an end that did not run came to is worked out in `_outcome_of`. Each `except` that catches every error says why. In `removal.py` the time a deletion waits for the turn lock is a constant, written once.

## prerequisites

- 429 (the names of the errors of a turn)
- 447, 448 (the dispatcher and the interrupter the two modules call)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_management/ending.py`, as card 429 leaves it
- `topologies/session/session_management/removal.py`
- `tests/orchestration/session_ending/test_session_ending.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Descendants end deepest first, and a failure of one is printed and goes no further.
- A fresh session is marked ended and its record is not opened.
- Any other failure of the session itself is raised.
- The text of the `TimeoutError` of a deletion is today's.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_management/ending.py`
- `topologies/session/session_management/removal.py`

### Edits

1. **`ending.py`**, in `interrupt_then_end`. Old:

```python
            except Exception as exc:  # noqa: BLE001
                traceback.print_exception(exc)
```

New:

```python
            except Exception as exc:  # noqa: BLE001 — the end goes on; the turn lock still guards it
                traceback.print_exception(exc)
```

2. `end_with_descendants`, the whole method. New:

```python
    def end_with_descendants(self, session_id: str, source: str) -> EndResult:
        manifest = self._catalog.get(session_id)
        if manifest is None:
            raise KeyError(f"unknown session_id {session_id!r}")
        for descendant in parent_links.descendants(self._catalog.list_all(), session_id):
            self._end_descendant(descendant.session_id)
        seq = tail_seq(Path(manifest.record_root))
        try:
            ended, record_root = self.interrupt_then_end(session_id, source, SESSION_END_SECONDS)
        except (
            SessionEndedMidTurnError,
            FreshSessionRequiresUserMessageError,
            TornRecordOnResumeError,
        ) as error:
            kind, status, detail = self._outcome_of(session_id, error)
            return EndResult(kind, status, seq, seq, manifest.record_root, detail)
        return EndResult(
            EndKind.ENDED, ended.status, seq, tail_seq(record_root), str(record_root)
        )
```

3. Above `_end_descendant`, a new method:

```python
    def _outcome_of(
        self, session_id: str, error: Exception
    ) -> tuple[EndKind, SessionStatus, str]:
        if isinstance(error, TornRecordOnResumeError):
            return EndKind.TORN, SessionStatus.INTERRUPTED, str(error)
        if isinstance(error, SessionEndedMidTurnError):
            return EndKind.ENDED_MID_TURN, SessionStatus.ENDED, ""
        self._catalog.update(session_id, status=SessionStatus.ENDED)
        return EndKind.FRESH, SessionStatus.ENDED, ""
```

4. In `_end_descendant`. Old:

```python
        except Exception:  # noqa: BLE001
            traceback.print_exc()
```

New:

```python
        except Exception:  # noqa: BLE001 — a child's failure does not stop its parent's end
            traceback.print_exc()
```

5. **`removal.py`**. Old:

```python
from topologies.session.turn_execution.queue import TurnQueue


class SessionRemoval:
```

New:

```python
from topologies.session.turn_execution.queue import TurnQueue

TURN_LOCK_SECONDS = 30


class SessionRemoval:
```

Old:

```python
        threading_lock = self._turn_queue.lock_for(session_id)
        if not threading_lock.acquire(timeout=30.0):
            raise TimeoutError(
                f"delete({session_id!r}): per-session lock not acquired within "
                f"30s (an in-flight turn is still running)"
            )
```

New:

```python
        turn_lock = self._turn_queue.lock_for(session_id)
        if not turn_lock.acquire(timeout=TURN_LOCK_SECONDS):
            raise TimeoutError(
                f"delete({session_id!r}): per-session lock not acquired within "
                f"{TURN_LOCK_SECONDS}s (an in-flight turn is still running)"
            )
```

Old:

```python
            threading_lock.release()
```

New:

```python
            turn_lock.release()
```

6. `uv run --project . ruff format topologies/session/session_management/ending.py topologies/session/session_management/removal.py`

### Content assertions

- `sh -c '! grep -nE "noqa: BLE001$" topologies/session/session_management/ending.py'`
- `sh -c 'test "$(grep -c "EndResult(" topologies/session/session_management/ending.py)" -eq 2'`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_management/ending.py topologies/session/session_management/removal.py` returns 0
- `uv run --project . ruff format --check topologies/session/session_management/ending.py topologies/session/session_management/removal.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,BLE001,S110 topologies/session/session_management/ending.py topologies/session/session_management/removal.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_management/ending.py topologies/session/session_management/removal.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session_ending tests/test_server_session_end.py tests/test_server_session_delete.py tests/test_session_composite_cascade_end_225b.py tests/test_session_composite_cascade_delete_225b.py tests/test_damage_inside_a_record.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_session_ending.py` reads the four outcomes, the order, the limits and the failures.

## rules

- 12: four constructions of one result are two.
- 14: one method goes through the end, and one says what an error means.
- 19: the two lines that catch every error carry their reason.

## done criteria

`end_with_descendants` builds one result for an end that ran and one for an end that did not.

## notes

`interrupt_then_end` keeps its name: the daemon's shutdown calls it, and its name is its order.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two modules, one concept.
