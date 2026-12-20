---
id: 637
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 637 — an interrupt is read from its query

*Committed in substrate-ui.*

## scope

In `backend/sessions/routes_end.py` what an interrupt asks for is a Struct, read and checked by one function. The route of an end and the route of an interrupt each read as their guards, the work and the answer. A test pins both refusals of the query.

## prerequisites

- 415 (changes the imports)
- 566 (changes `ending.py`)
- 459 (changes `cancel_wait.py`)
- 617 (changes the test), 618 (an app always has its sessions)
- 636 (changes `scripts/baselines/names.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `backend/sessions/routes_end.py`, as card 415 leaves it
- `backend/sessions/lifecycle.py`, as card 634 leaves it
- `topologies/session/session_inputs/cancel_wait.py`, `topologies/session/session_management/ending.py`
- `tests/test_server_session_interrupt.py`, `tests/test_server_session_end.py`

## signal contract

### Emits

- none — behavior-preserving. `SESSION_ENDED` and `INTERRUPT_ANSWERED` are written when and with what they are today.

### Consumes

- the files under `context_files`

### Invariants

- Both routes keep their answers, codes and texts. An end in the middle of a turn and an end of a damaged record answer 410.
- A wait is 3,000 ms unless the query says another, and 0 to 30,000. The wait is checked before the tier.
- An interrupt reaches into a descendant only when the query names its record.

## artifact contract

### Files created

- none

### Files modified

- `backend/sessions/routes_end.py`, whole
- `tests/test_server_session_interrupt.py`, one new test
- `scripts/baselines/names.json`

### Edits

1. **`tests/test_server_session_interrupt.py`**, at the end of the file. It is made and run first, on the code of today:

```python


@pytest.mark.parametrize(
    ("query", "refusal"),
    [
        ("max_wait_ms=soon", "max_wait_ms must be an integer, got 'soon'"),
        ("max_wait_ms=soon&tier=loud", "max_wait_ms must be an integer, got 'soon'"),
        ("tier=loud", "tier must be 'soft' or 'hard', got 'loud'"),
    ],
)
def test_an_interrupt_names_what_it_cannot_read(
    base: str, tmp_path: Path, query: str, refusal: str
) -> None:
    asked = {"driver": "deterministic", "workspace": str(tmp_path / "workspace")}
    created = call("POST", base + "/api/session", asked)[1]
    interrupt = f"{base}/api/session/{created['session_id']}/interrupt?{query}"
    assert call("POST", interrupt) == (400, {"error": refusal})
```

```
uv run --project . python -m pytest tests/test_server_session_interrupt.py -q -p no:cacheprovider
```

2. **`backend/sessions/routes_end.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Ending a session, and interrupting the turn it is running."""

from __future__ import annotations

from pathlib import Path
from urllib.parse import parse_qs, urlparse

from msgspec import Struct
from signals_gen import (
    InterruptAnsweredScope,
    InterruptAnsweredTier,
    SessionEndedOutcome,
    Signal,
)

from backend.exchange import Exchange
from backend.sessions.lifecycle import FRESH_SESSION_NEVER_OPENED, SESSION_ENDED_MID_TURN
from backend.trace import TRACE
from topologies.session.session_inputs.cancel_wait import cancel_and_wait
from topologies.session.session_management.ending import EndKind, EndResult

_MAX_WAIT_MS = 30_000


def _end_answer(result: EndResult) -> dict[str, object]:
    answer: dict[str, object] = {
        "seq": result.seq,
        "status": result.status,
        "final_seq": result.final_seq,
        "record": result.record,
    }
    if result.kind == EndKind.FRESH:
        answer["reason"] = FRESH_SESSION_NEVER_OPENED
    return answer


def session_end(exchange: Exchange, session_id: str) -> None:
    sessions = exchange.app.sessions
    if sessions.catalog.get(session_id) is None:
        exchange.error(404, f"unknown session_id {session_id!r}")
        return
    try:
        named = exchange.read_json_body().get("source")
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    source = named if isinstance(named, str) and named else "user_end"
    try:
        result = sessions.ending.end_with_descendants(session_id, source)
    except Exception as exc:  # noqa: BLE001 — any fault of an end is a 500 that names its type
        exchange.fault(exc)
        return
    TRACE.emit(
        Signal.SESSION_ENDED,
        {
            "session_id": session_id,
            "outcome": SessionEndedOutcome(result.kind.value),
            "seq": result.final_seq,
        },
    )
    if result.kind == EndKind.ENDED_MID_TURN:
        exchange.json({"status": result.status, "error": SESSION_ENDED_MID_TURN}, 410)
        return
    if result.kind == EndKind.TORN:
        exchange.record_torn(result.detail)
        return
    exchange.json(_end_answer(result))


class _Interrupt(Struct, frozen=True):
    max_wait_ms: int
    tier: InterruptAnsweredTier
    record_root: str

    @property
    def scope(self) -> InterruptAnsweredScope:
        return (
            InterruptAnsweredScope.DESCENT if self.record_root else InterruptAnsweredScope.SESSION
        )


def _asked_interrupt(query: dict[str, list[str]]) -> _Interrupt:
    asked_wait = query.get("max_wait_ms", ["3000"])[0]
    try:
        max_wait_ms = max(0, min(_MAX_WAIT_MS, int(asked_wait)))
    except ValueError as exc:
        raise ValueError(f"max_wait_ms must be an integer, got {asked_wait!r}") from exc
    tier = query.get("tier", ["hard"])[0]
    if tier not in list(InterruptAnsweredTier):
        raise ValueError(f"tier must be 'soft' or 'hard', got {tier!r}")
    record_root = query.get("record_root", [""])[0].strip()
    return _Interrupt(max_wait_ms, InterruptAnsweredTier(tier), record_root)


def session_interrupt(exchange: Exchange, session_id: str) -> None:
    sessions = exchange.app.sessions
    manifest = sessions.catalog.get(session_id)
    if manifest is None:
        exchange.error(404, f"unknown session_id {session_id!r}")
        return
    try:
        asked = _asked_interrupt(parse_qs(urlparse(exchange.path).query))
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    outcome = cancel_and_wait(
        sessions.interrupter,
        session_id,
        asked.tier.value,
        Path(asked.record_root or manifest.record_root),
        asked.max_wait_ms / 1000.0,
        in_descent=bool(asked.record_root),
    )
    interrupted = outcome.reference is not None
    TRACE.emit(
        Signal.INTERRUPT_ANSWERED,
        {
            "session_id": session_id,
            "interrupted": interrupted,
            "landed": interrupted and outcome.landed,
            "tier": asked.tier,
            "scope": asked.scope,
        },
    )
    if not interrupted:
        exchange.json({"interrupted": False, "landed": False, "session_id": session_id})
        return
    exchange.json(
        {
            "interrupted": True,
            "landed": outcome.landed,
            "pending": outcome.pending,
            "tier": asked.tier,
            "signal": outcome.signal,
            "producer": outcome.reference,
            "session_id": session_id,
            "scope": asked.scope,
            "record_root": asked.record_root,
        }
    )
```

3. The baseline:

```
perl -ni -e 'print unless m{"substrate-ui/backend/sessions/routes_end\.py"}' scripts/baselines/names.json
```

### Content assertions

- `sh -c 'test "$(grep -c "parse_qs(urlparse" backend/sessions/routes_end.py)" -eq 1'`
- `sh -c '! grep -n "routes_end.py" scripts/baselines/names.json'`

### Command exit codes

- `uv run --project . ruff check backend/sessions tests/test_server_session_interrupt.py` returns 0
- `uv run --project . ruff format --check backend/sessions tests/test_server_session_interrupt.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 backend/sessions/routes_end.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/sessions/routes_end.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_server_session_interrupt.py tests/test_server_session_end.py tests/test_end_interrupts_running_turn_107.py tests/test_session_composite_cascade_end_225b.py tests/test_handler_dispatch.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_server_session_interrupt.py` interrupts a running model through the route and reads the record; `test_server_session_end.py` ends sessions of each kind.

## rules

- 14 and 16: the query is checked once, and the route reads a value that is right.
- 15: the scope of an interrupt is asked of it.
- 19: the refusal keeps the error it came from. The one broad catch says why it is there.

## done criteria

The query of an interrupt is parsed once, and the tiers are the members of one `Enum`.

## notes

The answer's `tier` and `scope` are members of a `StrEnum`, whose JSON is the word of today.

Both routes answered 503 for an app without sessions. Card 618 makes the sessions with the app, so the branches go.

The broad catch stays. The handler's own would answer the same 500, but `API_REFUSED.cause` would name the handler.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file and its test, with the baseline.
