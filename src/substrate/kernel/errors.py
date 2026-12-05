# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Typed exceptions raised before/around a run (design spec §6.3).

Things that happen *during* a run land on the log as events; these are the
small set of conditions the bus itself can't carry (registration, file/lock,
fsync, reentrancy). All carry the same kind of typed fields the log events would.
"""

from __future__ import annotations

import functools
from collections.abc import AsyncIterator, Callable
from typing import Any


def describe_error(exc: BaseException, *, _depth: int = 0) -> str:
    """An exception as the text a record or a message carries (kernel sprint 297; design spec §6.2:
    the detail names the place, the value and the rule). `TypeName: str(exc)`, the class alone when
    `str` is empty, then `; caused by ...` for an explicit `__cause__`, three levels at most.
    `repr()` is not used: for an `OSError` it keeps errno and the OS text and drops the path."""
    text = str(exc)
    head = f"{type(exc).__name__}: {text}" if text else type(exc).__name__
    cause = exc.__cause__
    if cause is not None and _depth < 2:
        return f"{head}; caused by {describe_error(cause, _depth=_depth + 1)}"
    return head


class SubstrateError(Exception):
    """Base for all substrate-raised exceptions."""


class FrameTooLargeError(SubstrateError):
    """A framed event exceeds FRAME_MAX_BYTES; the payload belongs in the blob
    store (technical §3.3)."""


class TornFrameError(SubstrateError):
    """A frame line is unparseable or missing its crc (recovery cut point, §3.3)."""


class CRCMismatchError(SubstrateError):
    """A frame's recomputed crc32 does not match its stored crc (torn write, §3.3)."""


class RecordIncompleteError(SubstrateError):
    """A record has no terminal substrate.RunFinalised (e.g. torn at seq N, §5.2)."""


class RecordGapError(SubstrateError):
    """The read path found a hole in the seq sequence — a sealed segment lost (deleted, truncated
    mid-frame, or corrupted) so the yielded stream is non-contiguous. Per technical §3.5/§3.6 a gap
    proves data loss and the reader MUST report it rather than silently fold it away."""


class UnsupportedFrameVersion(SubstrateError):
    """A frame's schema version is newer than this reader supports (product spec F-SCHEMA-3: honest
    refusal, not reinterpretation). Names the kind and the version the frame carries."""

    def __init__(self, kind: str, version: int, supported: int) -> None:
        self.kind = kind
        self.version = version
        self.supported = supported
        super().__init__(
            f"{kind}@{version}: this reader supports {kind} up to version {supported}; "
            f"the record was written by a newer substrate"
        )


class FsyncError(SubstrateError):
    """fsync failed; the medium is untrustworthy. The writer must NOT write
    RunFinalised on it — close, crash, let recovery report the truncated tail
    (technical §5.2, the fsyncgate lesson)."""


class BusLockedError(SubstrateError):
    """A persistent-bus root is already locked by another runtime (technical §11).
    Carries the advisory lock contents (pid, hostname, start time)."""

    def __init__(self, message: str, advisory: dict[str, object] | None = None) -> None:
        super().__init__(message)
        self.advisory = advisory or {}


class UnsupportedPlatformError(SubstrateError):
    """A correctness primitive is unavailable on this platform — e.g. persistent
    buses on Windows (technical §11; N-PORT-1). Raised at configuration time."""


class ReentrantAppendError(SubstrateError):
    """A submit() was reached synchronously from inside the append cycle
    (View/Predicate/input_builder/transform) — a programming bug (technical §6.2)."""


class InputTypeError(SubstrateError):
    """A resolved Producer input contains a type outside the accepted set (technical §8.3 /
    F-PROD-3, amended 2026-10-09): raw bytes, handles, datetimes, arbitrary objects, mutable
    Structs or non-string mapping keys. Each Producer receives its own copy of the recorded
    input, decoded from the canonical bytes the record holds."""


class ProducerNotFound(SubstrateError):
    """A provenance/inspection query named a Producer instance not in the record."""


class SequenceOutOfRange(SubstrateError):
    """A view_at / inspection query named a sequence number outside the record."""


# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""failure — `on_failure`, the Decorator that declares what a failed Producer body means (stage 9).

A Producer body is an async generator function: it takes the trigger's input and yields events.
Most bodies let an exception propagate, and the kernel turns it into `ProducerFailed`. A body that
must keep its round going (a drafter whose missing Candidate would leave the round one verdict short
of N) used to catch the exception inline and yield a failure-marked normal event. That choice was
buried inside the body. `on_failure(body, emit=...)` names it: the body is written to raise, and the
Decorator holds the failure path, the way `RateLimitedResponder` wraps a `Responder`.

Built on the public body interface only (`Callable[[input], AsyncIterator[event]]`); it imports
nothing from the kernel. It catches `Exception`, never `BaseException`, so cancellation and
`GeneratorExit` pass through.
"""

# (from __future__/functools/AsyncIterator imports pruned after the merge; top of file has them)


def on_failure(
    body: Callable[[Any], AsyncIterator[Any]],
    *,
    emit: Callable[[Any, Exception], Any],
) -> Callable[[Any], AsyncIterator[Any]]:
    """Wrap `body` so that an exception it raises becomes one event, `emit(input, exc)`.

    Events the body yielded before raising pass through unchanged and in order; the `emit` event
    follows them, and the wrapped body then ends normally. A body that does not raise is passed
    through event for event. `emit` receives the same input the body received and the exception, and
    returns the single event to record in place of the failure."""

    @functools.wraps(body)
    async def wrapped(inp: Any) -> AsyncIterator[Any]:
        try:
            async for event in body(inp):
                yield event
        except Exception as exc:  # noqa: BLE001 — the one declared swallow: `emit` records the failure
            yield emit(inp, exc)

    return wrapped
