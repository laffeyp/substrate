# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`RunResult` and the ambient reads of the run a coroutine executes in."""

from __future__ import annotations

import contextvars
from pathlib import Path
from typing import TYPE_CHECKING, Any

from msgspec import Struct

from .constants import RunStatus
from .event import Event

if TYPE_CHECKING:
    from .runtime import Runtime


class RunResult(Struct, frozen=True):
    """What `Runtime.run()` / `.resume()` returns: the run's outcome and where its record lives.

    `status` is "finalised" (reached a terminal), "paused" (halted on pause-await-input,
    resumable), or "failed". `record_root` is the on-disk run record — the canonical account;
    `final_event` is the last bus event (or None); `finalisation_payload` is the optional output
    a TerminationPolicy attached at finalise. `run_id` survives across a resume."""

    run_id: str
    record_root: str
    status: RunStatus  # FINALISED, PAUSED or FAILED
    final_event: Event | None
    elapsed_seconds: float
    finalisation_payload: Any | None


# ContextVar set at _drive entry; readable from any coroutine or worker
# thread the runtime spawns. Phase 8 item 8 uses this so a tool body
# running in `asyncio.to_thread` can emit `ToolProgress` mid-execution
# without threading a runtime handle through every producer-body layer.
# asyncio.to_thread copies the caller's context, so a body called via
# `await asyncio.to_thread(entry.run, args)` reads the same value set
# on the coroutine that started the thread.

_CURRENT_RUNTIME: contextvars.ContextVar["Runtime | None"] = contextvars.ContextVar(
    "substrate._CURRENT_RUNTIME", default=None
)


def current_record_root() -> Path | None:
    """The record of the run the calling code executes in, or None outside a run (K268).

    A Producer reads seqs of its own record by a ticket that names only the range
    (`api.read_range`): the ticket is recorded, and a recorded path would make the record's bytes
    depend on where the record sits. Set for every coroutine and worker thread of the run, like
    `_CURRENT_RUNTIME`.
    """
    runtime = _CURRENT_RUNTIME.get()
    return runtime._record_root if runtime is not None else None
