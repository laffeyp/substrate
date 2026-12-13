# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Session registry — the daemon-side name index + manifest catalog.

Piece C Named standing sessions are the
daily-driver's identity: `substrate chat --name reviewer` opens a persistent
record under `~/.substrate/sessions/<session_id>/`, and every later resume
finds it by the same name. The registry:

  - **In-memory** name → session_id + per-session `threading.Lock` map + the
    manifest for every session on disk. (The earlier draft carried an
    `asyncio.Lock` map alongside the threading one; piece-C review finding 3
    collapsed the two — every caller of `turn_sync`, delegate wire and daemon
    POST /turn handler alike, dispatches on a thread, so one primitive covers
    the invariant.)
  - **Persistent** name index at `~/.substrate/sessions/by-name.json`. Atomic
    writes under `fcntl.flock` on the file itself so a second creator with a
    colliding name gets a 409 shape, never a corrupted index.
  - **Per-session manifest** at `~/.substrate/sessions/<session_id>/manifest.json`,
    rewritten on every state change. The record is the source of truth; the
    manifest is a hint the boot scan reads to rebuild the in-memory catalog.
  - **Boot scan** walks `~/.substrate/sessions/*/`, checks each record's status
    via `recover_open_segment` (hot segment → `interrupted`) and read_record
    (RunFinalised present → `ended`; otherwise → `parked`), and rewrites the
    manifest status field to match reality.

Canonical home registry (WORKING_AGREEMENT.md) lists:
  - Session manifest: `~/.substrate/sessions/<session_id>/manifest.json`
  - Name → session_id index: `~/.substrate/sessions/by-name.json`
  - Session registry (in-memory): this module.

Everything material rides the record. The manifest is recoverable from the
record's `substrate.RunStarted` payload alone (`runtime.py:_manifest:452-532`);
this module keeps it as a hint so a daemon boot does not need to open every
record's writer just to enumerate what exists.

Structure: `SessionRegistry` is a facade that owns the shared
in-memory state and composes three services, each a job:

  - `_SessionNameIndex` — the name → session_id index and the manifest catalog
    as a set of sessions: boot_scan, create, set_name, by_name, get, list_all,
    list_children, descendants, has_session_dir, delete (plus the by-name
    read/write helpers and `_FlockedIndex`).
  - `_SessionManifestStore` — one session's manifest as mutable state: set_tools,
    set_per_turn, set_driver_params, set_bundle, set_controls, set_driver,
    update_status, append_event, and the `_update_manifest` read-modify-write.
  - `_SessionTurnDispatcher` — running a turn against a standing session:
    turn_sync, try_enqueue_turn, dequeue_turn, turn_queue_cap, next_turn_index,
    advance_turn_index, interrupt, and the worker-thread drivers.

The services hold a back-reference to the facade and read and write the shared
state on it (`_manifests`, `_by_name`, `_turn_threading_locks`,
`_running_handles`, `_queue_depths`, …), so the state stays reachable on the
`SessionRegistry` instance — the daemon and the tests address it there. The
facade's public surface and this module's exported names are unchanged.
"""

from __future__ import annotations

import concurrent.futures
import asyncio
import fcntl
import json
import os
import re
import tempfile
import threading
import time
from collections.abc import Callable
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

from msgspec import Struct

from substrate.kernel.kinds import RUN_FINALISED, RunStatus, TERMINATION_MATCHED
from substrate.kernel.errors import RecordGapError
from substrate.kernel.log.record_reader import (
    has_torn_tail,
    read_first_envelope,
    read_last_envelope,
    read_record,
    resolve_blob_payload,
)
from substrate.kernel.external_event import RecordNotAtRestError, append_at_rest
from substrate.kernel.runtime import Runtime
from substrate.kernel.termination import Decision
from substrate.models import DriverParamKey
from substrate.kernel.errors import CRCMismatchError
from .mcp_channel import McpChannels

if TYPE_CHECKING:
    from substrate.kernel.topology import Topology


class SessionStatus(StrEnum):
    RUNNING = "running"
    PARKED = "parked"
    INTERRUPTED = "interrupted"
    ENDED = "ended"


class WorkspaceShape(StrEnum):
    FLAT = "flat"
    WORKTREE = "worktree"
    ISOLATE = "isolate"


def _sessions_base_default() -> Path:
    from substrate.home import substrate_home

    return substrate_home() / "sessions"


_BY_NAME_FILENAME = "by-name.json"
_BY_NAME_LOCK_FILENAME = ".by-name.lock"
_MANIFEST_FILENAME = "manifest.json"


class SessionManifest(Struct, frozen=True):
    session_id: str
    name: str | None
    created_at: float
    driver: str
    workspace: str
    workspace_shape: str
    record_root: str
    status: SessionStatus
    bundle: str | None
    seed: str
    tools: tuple[str, ...] | None = None
    role: str = "default"
    per_turn: str = ""
    composite_of: str | None = None
    driver_params: dict[str, Any] | None = None
    length: str | None = None
    tone: str | None = None
    handoff: str | None = None
    continued_session: str | None = None
    language: bool = True


def _check_controls(length: str | None, tone: str | None, handoff: str | None = None) -> None:
    from .vocabulary import HandoffPosition, LengthPosition, TonePosition

    if handoff is not None:
        try:
            HandoffPosition(handoff)
        except ValueError as exc:
            raise ValueError(
                f"handoff must be one of {[p.value for p in HandoffPosition]}; got {handoff!r}"
            ) from exc

    if length is not None:
        try:
            LengthPosition(length)
        except ValueError as exc:
            raise ValueError(
                f"length must be one of {[p.value for p in LengthPosition]}; got {length!r}"
            ) from exc
    if tone is not None:
        try:
            TonePosition(tone)
        except ValueError as exc:
            raise ValueError(
                f"tone must be one of {[p.value for p in TonePosition]}; got {tone!r}"
            ) from exc


class NameCollision(Exception):
    def __init__(self, name: str, existing_session_id: str) -> None:
        super().__init__(f"session name {name!r} already taken by {existing_session_id!r}")
        self.name = name
        self.existing_session_id = existing_session_id


class SessionEndedMidTurn(Exception):
    pass


class SessionBusy(TimeoutError):
    pass


class FreshSessionRequiresUserMessage(Exception):
    pass


class TornRecordOnResume(Exception):
    def __init__(self, session_id: str, record_root: Path, cause: BaseException) -> None:
        super().__init__(
            f"session {session_id!r}: record at {record_root} is torn ({type(cause).__name__}: "
            f"{cause}); refusing to dispatch Runtime.run (would double-head) or Runtime.resume "
            f"(would inherit the torn tail). Fix: quarantine the record and open a new session."
        )
        self.session_id = session_id
        self.record_root = record_root
        self.cause = cause


PENDING_INTERRUPT: dict[str, Any] = {"kind": "pending", "instance": "", "parent": None}


class TurnHandle:
    __slots__ = ("loop", "task", "runtime", "pending", "record_root_key")

    def __init__(self) -> None:
        self.record_root_key: str | None = None
        self.loop: asyncio.AbstractEventLoop | None = None
        self.task: asyncio.Task[Any] | None = None
        self.runtime: Runtime | None = None
        self.pending: tuple[str, str] | None = None


def record_root_key(record_root: str | Path) -> str:
    return str(Path(record_root).resolve())


SessionTopologyFactory = Callable[
    ["SessionManifest", Any],
    "Topology",
]


def _atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_str = tempfile.mkstemp(prefix=".tmp.", dir=str(path.parent))
    tmp = Path(tmp_str)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fp:
            json.dump(data, fp, indent=2, sort_keys=True)
            fp.flush()
            os.fsync(fp.fileno())
        tmp.replace(path)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


class _SessionNameIndex:
    def __init__(self, reg: "SessionRegistry") -> None:
        self._reg = reg

    def boot_scan(self) -> list[str]:
        reg = self._reg
        skipped: list[str] = []
        with reg._manifest_write_lock:
            reg._by_name = {**self._read_by_name_index(), **reg._by_name}
        for session_dir in sorted(reg._base.iterdir()):
            if not session_dir.is_dir():
                continue
            if session_dir.name == "wt":
                continue
            manifest_path = session_dir / _MANIFEST_FILENAME
            if not manifest_path.exists():
                continue
            seen = reg._manifests.get(session_dir.name)
            try:
                raw = json.loads(manifest_path.read_text(encoding="utf-8"))
                manifest = _manifest_from_dict(raw)
            except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError):
                skipped.append(session_dir.name)
                continue
            if manifest.status == SessionStatus.ENDED:
                true_status = SessionStatus.ENDED
            else:
                true_status = _scan_record_status(Path(manifest.record_root))
            with reg._manifest_write_lock:
                if reg._manifests.get(manifest.session_id) is not seen:
                    continue
                if true_status != manifest.status:
                    manifest = _replace(manifest, status=true_status)
                    _atomic_write_json(manifest_path, _manifest_to_dict(manifest))
                reg._manifests[manifest.session_id] = manifest
        with reg._manifest_write_lock, _flocked(reg._base / _BY_NAME_FILENAME) as index:
            for name in [n for n, sid in index.items() if sid not in reg._manifests]:
                del index[name]
            reg._by_name = dict(index)
        return skipped

    def create(
        self,
        *,
        session_id: str,
        name: str | None,
        driver: str,
        workspace: str,
        workspace_shape: str,
        bundle: str | None,
        seed: str,
        role: str = "default",
        tools: tuple[str, ...] | None = None,
        composite_of: str | None = None,
        created_at: float | None = None,
        driver_params: dict[str, Any] | None = None,
        length: str | None = None,
        tone: str | None = None,
        branch: str | None = None,
        handoff: str | None = None,
        continued_session: str | None = None,
        make_repository: bool = True,
    ) -> SessionManifest:
        reg = self._reg
        _check_controls(length, tone, handoff)
        from .workspace import ensure_repository, make_worktree

        if make_repository:
            ensure_repository(Path(workspace))
        elif branch is not None:
            raise ValueError("a branch needs a repository; make_repository=False names none")
        if branch is not None:
            workspace = str(make_worktree(Path(workspace), branch, reg._base / "wt" / session_id))
            workspace_shape = WorkspaceShape.WORKTREE
        manifest = SessionManifest(
            session_id=session_id,
            name=name,
            created_at=created_at if created_at is not None else time.time(),
            driver=driver,
            workspace=workspace,
            workspace_shape=workspace_shape,
            record_root=str(reg._base / session_id / "record"),
            status=SessionStatus.RUNNING,
            bundle=bundle,
            seed=seed,
            role=role,
            tools=tools,
            composite_of=composite_of,
            driver_params=driver_params,
            length=length,
            tone=tone,
            handoff=handoff,
            continued_session=continued_session,
        )
        session_dir = reg._base / session_id
        if name is not None:
            with _flocked(reg._base / _BY_NAME_FILENAME) as index:
                if name in index and index[name] != session_id:
                    raise NameCollision(name=name, existing_session_id=index[name])
                index[name] = session_id
                reg._by_name = dict(index)
                session_dir.mkdir(parents=True, exist_ok=True)
                _atomic_write_json(session_dir / _MANIFEST_FILENAME, _manifest_to_dict(manifest))
                reg._manifests[session_id] = manifest
        else:
            session_dir.mkdir(parents=True, exist_ok=True)
            _atomic_write_json(session_dir / _MANIFEST_FILENAME, _manifest_to_dict(manifest))
            reg._manifests[session_id] = manifest
        return manifest

    def set_name(self, session_id: str, name: str) -> SessionManifest:
        reg = self._reg
        if session_id not in reg._manifests:
            raise KeyError(f"unknown session_id {session_id!r}")
        with reg._manifest_write_lock:
            manifest = reg._manifests.get(session_id)
            if manifest is None:
                raise KeyError(f"unknown session_id {session_id!r}")
            with _flocked(reg._base / _BY_NAME_FILENAME) as index:
                if name in index and index[name] != session_id:
                    raise NameCollision(name=name, existing_session_id=index[name])
                if manifest.name is not None and manifest.name in index:
                    del index[manifest.name]
                index[name] = session_id
                reg._by_name = dict(index)
            updated = _replace(manifest, name=name)
            _atomic_write_json(
                reg._base / session_id / _MANIFEST_FILENAME, _manifest_to_dict(updated)
            )
            reg._manifests[session_id] = updated
        return updated

    def by_name(self, name: str) -> str | None:
        return self._reg._by_name.get(name)

    def get(self, session_id: str) -> SessionManifest | None:
        return self._reg._manifests.get(session_id)

    def list_all(self) -> list[SessionManifest]:
        reg = self._reg
        with reg._manifest_write_lock:
            return list(reg._manifests.values())

    def list_children(self, parent_id: str) -> list[SessionManifest]:
        return [m for m in self._reg.list_all() if m.composite_of == parent_id]

    def descendants(self, parent_id: str) -> list[SessionManifest]:
        reg = self._reg
        out: list[SessionManifest] = []
        seen = {parent_id}

        def walk(pid: str) -> None:
            for child in reg.list_children(pid):
                if child.session_id in seen:
                    continue
                seen.add(child.session_id)
                walk(child.session_id)
                out.append(child)

        walk(parent_id)
        return out

    def has_session_dir(self, session_id: str) -> bool:
        return (self._reg._base / session_id).exists()

    def delete(self, session_id: str) -> SessionManifest:
        reg = self._reg
        manifest = reg._manifests.get(session_id)
        if manifest is None:
            raise KeyError(f"unknown session_id {session_id!r}")
        if manifest.status == SessionStatus.RUNNING:
            reg.interrupt(session_id, tier="hard")
        threading_lock = reg._turn_threading_locks.setdefault(session_id, threading.Lock())
        if not threading_lock.acquire(timeout=30.0):
            raise TimeoutError(
                f"delete({session_id!r}): per-session lock not acquired within "
                f"30s (an in-flight turn is still running)"
            )
        try:
            with reg._manifest_write_lock:
                manifest = reg._manifests.get(session_id)
                if manifest is None:
                    raise KeyError(f"unknown session_id {session_id!r}")
                if manifest.name is not None:
                    with _flocked(reg._base / _BY_NAME_FILENAME) as index:
                        if index.get(manifest.name) == session_id:
                            del index[manifest.name]
                        reg._by_name = dict(index)
                manifest_path = reg._base / session_id / _MANIFEST_FILENAME
                try:
                    manifest_path.unlink()
                except FileNotFoundError:
                    pass
                reg._manifests.pop(session_id, None)
                reg._turn_threading_locks.pop(session_id, None)
        finally:
            threading_lock.release()
        _stop_background_tasks(self._reg, session_id, "its session was deleted")
        return manifest

    def _read_by_name_index(self) -> dict[str, str]:
        path = self._reg._base / _BY_NAME_FILENAME
        if not path.exists():
            return {}
        try:
            with path.open("r", encoding="utf-8") as fp:
                fcntl.flock(fp.fileno(), fcntl.LOCK_SH)
                try:
                    data = json.load(fp)
                finally:
                    fcntl.flock(fp.fileno(), fcntl.LOCK_UN)
        except (OSError, json.JSONDecodeError):
            return {}
        return {str(k): str(v) for k, v in data.items()} if isinstance(data, dict) else {}

    def _write_by_name_index(self) -> None:
        _atomic_write_json(self._reg._base / _BY_NAME_FILENAME, dict(self._reg._by_name))


class _SessionManifestStore:
    def __init__(self, reg: "SessionRegistry") -> None:
        self._reg = reg

    def set_tools(self, session_id: str, tools: tuple[str, ...] | None) -> SessionManifest:
        reg = self._reg
        if session_id not in reg._manifests:
            raise KeyError(f"unknown session_id {session_id!r}")
        return reg._update_manifest(session_id, tools=tools)

    def set_per_turn(self, session_id: str, per_turn: str) -> SessionManifest:
        reg = self._reg
        if session_id not in reg._manifests:
            raise KeyError(f"unknown session_id {session_id!r}")
        return reg._update_manifest(session_id, per_turn=per_turn)

    def set_driver_params(self, session_id: str, params: dict[str, Any] | None) -> SessionManifest:
        reg = self._reg
        if session_id not in reg._manifests:
            raise KeyError(f"unknown session_id {session_id!r}")
        if params is not None:
            allowed: dict[DriverParamKey, type | tuple[type, ...]] = {
                DriverParamKey.THINK: bool,
                DriverParamKey.MAX_TOKENS: int,
                DriverParamKey.TIMEOUT: (int, float),
                DriverParamKey.NUM_CTX: int,
                DriverParamKey.DRIVER_VERSION: str,
                DriverParamKey.CACHE_LAYOUT: bool,
                DriverParamKey.SCRIPT: list,
                DriverParamKey.REASONING_EFFORT: str,
            }
            allowed_names = {k.value for k in allowed}
            unknown = set(params.keys()) - allowed_names
            if unknown:
                raise ValueError(
                    f"driver_params: unknown keys {sorted(unknown)}; "
                    f"allowed: {sorted(allowed_names)}"
                )
            for key_enum, expected in allowed.items():
                key = key_enum.value
                if key not in params:
                    continue
                value = params[key]
                if key_enum is DriverParamKey.CACHE_LAYOUT and not isinstance(value, bool):
                    raise ValueError(
                        f"driver_params.cache_layout must be a bool; got {type(value).__name__}"
                    )
                if key_enum is DriverParamKey.THINK and not isinstance(value, bool):
                    raise ValueError(
                        f"driver_params.think must be a bool; got {type(value).__name__}"
                    )
                if (
                    expected is not str
                    and key_enum not in (DriverParamKey.THINK, DriverParamKey.CACHE_LAYOUT)
                    and isinstance(value, bool)
                ):
                    raise ValueError(f"driver_params.{key} must be numeric, not bool")
                if not isinstance(value, expected):
                    exp_name = (
                        expected.__name__
                        if isinstance(expected, type)
                        else "|".join(t.__name__ for t in expected)
                    )
                    raise ValueError(
                        f"driver_params.{key} must be {exp_name}; got {type(value).__name__}"
                    )
                if key_enum is DriverParamKey.SCRIPT and not all(
                    isinstance(step, list)
                    and len(step) == 2
                    and isinstance(step[0], str)
                    and isinstance(step[1], list)
                    for step in cast(list[Any], value)
                ):
                    raise ValueError("driver_params.script must be a list of [tool, args] pairs")
                if key_enum is DriverParamKey.REASONING_EFFORT and not (
                    isinstance(value, str) and re.fullmatch(r"[a-z][a-z0-9-]{0,15}", value)
                ):
                    raise ValueError(
                        f"driver_params.reasoning_effort must match [a-z][a-z0-9-]{{0,15}}; "
                        f"got {value!r}"
                    )
                if key_enum is DriverParamKey.MAX_TOKENS:
                    v_int = cast(int, value)
                    if v_int < 0:
                        raise ValueError(f"driver_params.max_tokens must be ≥ 0; got {v_int}")
                if key_enum is DriverParamKey.NUM_CTX:
                    v_int = cast(int, value)
                    if v_int < 1:
                        raise ValueError(f"driver_params.num_ctx must be ≥ 1; got {v_int}")
                if key_enum is DriverParamKey.TIMEOUT:
                    v_num = cast(float, value)
                    if v_num <= 0:
                        raise ValueError(f"driver_params.timeout must be > 0; got {v_num}")
        return reg._update_manifest(session_id, driver_params=params)

    def set_bundle(self, session_id: str, bundle: str | None) -> SessionManifest:
        reg = self._reg
        if session_id not in reg._manifests:
            raise KeyError(f"unknown session_id {session_id!r}")
        if bundle is not None:
            from .bundles import load_bundle

            load_bundle(bundle)
        return reg._update_manifest(session_id, bundle=bundle)

    def set_controls(
        self,
        session_id: str,
        *,
        length: str | None,
        tone: str | None,
        handoff: str | None = None,
    ) -> SessionManifest:
        reg = self._reg
        if session_id not in reg._manifests:
            raise KeyError(f"unknown session_id {session_id!r}")
        _check_controls(length, tone, handoff)
        return reg._update_manifest(session_id, length=length, tone=tone, handoff=handoff)

    def set_language(self, session_id: str, language: bool) -> SessionManifest:
        reg = self._reg
        if session_id not in reg._manifests:
            raise KeyError(f"unknown session_id {session_id!r}")
        return reg._update_manifest(session_id, language=language)

    def set_driver(self, session_id: str, driver: str) -> SessionManifest:
        reg = self._reg
        if session_id not in reg._manifests:
            raise KeyError(f"unknown session_id {session_id!r}")
        return reg._update_manifest(session_id, driver=driver)

    def append_event(
        self, session_id: str, event: Any, *, timeout_seconds: float = 30.0
    ) -> dict[str, Any]:
        import concurrent.futures

        reg = self._reg
        manifest = reg._manifests.get(session_id)
        if manifest is None:
            raise KeyError(f"unknown session_id {session_id!r}")
        record_root = Path(manifest.record_root)
        threading_lock = reg._turn_threading_locks.setdefault(session_id, threading.Lock())
        deadline = time.monotonic() + timeout_seconds
        while True:
            if threading_lock.acquire(blocking=False):
                try:
                    last = read_last_envelope(record_root)
                    if last is not None and last.get("kind") == RUN_FINALISED:
                        raise RecordNotAtRestError(
                            f"the session's record at {record_root} ended with RunFinalised; "
                            f"an edit does not start a new run"
                        )
                    return {"written": "at_rest", "seq": append_at_rest(record_root, event)}
                finally:
                    threading_lock.release()
            handle = reg._running_handles.get(session_id)
            runtime = handle.runtime if handle is not None else None
            loop = handle.loop if handle is not None else None
            if runtime is not None and loop is not None:
                fut: concurrent.futures.Future[bool] = concurrent.futures.Future()
                live_runtime = runtime

                def _inject() -> None:
                    try:
                        if not live_runtime.is_running():
                            fut.set_result(False)
                            return
                        live_runtime.inject_event(event)
                        fut.set_result(True)
                    except Exception as exc:  # noqa: BLE001 — carry to the caller thread
                        fut.set_exception(exc)

                try:
                    loop.call_soon_threadsafe(_inject)
                    if fut.result(timeout=1.0):
                        return {"written": "live", "seq": None}
                except (RuntimeError, concurrent.futures.TimeoutError):
                    pass
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(
                    f"append_event({session_id!r}): no running turn and the per-session lock "
                    f"not acquired within {timeout_seconds}s"
                )
            if threading_lock.acquire(timeout=min(0.05, remaining)):
                threading_lock.release()

    def update_status(self, session_id: str, status: SessionStatus) -> SessionManifest:
        return self._reg._update_manifest(session_id, status=status)

    def _update_manifest(self, session_id: str, **fields: Any) -> SessionManifest:
        reg = self._reg
        with reg._manifest_write_lock:
            manifest = reg._manifests.get(session_id)
            if manifest is None:
                raise KeyError(f"unknown session_id {session_id!r}")
            updated = _replace(manifest, **fields)
            _atomic_write_json(
                reg._base / session_id / _MANIFEST_FILENAME, _manifest_to_dict(updated)
            )
            reg._manifests[session_id] = updated
            return updated


class _SessionTurnDispatcher:
    def __init__(self, reg: "SessionRegistry") -> None:
        self._reg = reg

    def turn_sync(
        self,
        session_id: str,
        resume_event: Any = None,
        *,
        timeout_seconds: float | None = None,
        resume_event_builder: Callable[[SessionManifest, Path], Any] | None = None,
        lock_timeout_seconds: float | None = None,
    ) -> tuple[SessionManifest, Path]:
        reg = self._reg
        if reg._session_topology_factory is None:
            raise RuntimeError(
                "SessionRegistry.turn_sync: no session_topology_factory was injected at "
                "construction. Daemon (substrate-ui/server.py) supplies one at boot; "
                "tests must pass one to SessionRegistry(...) explicitly."
            )
        manifest = reg._manifests.get(session_id)
        if manifest is None:
            raise KeyError(f"unknown session_id {session_id!r}")
        threading_lock = reg._turn_threading_locks.setdefault(session_id, threading.Lock())
        if not threading_lock.acquire(
            timeout=-1 if lock_timeout_seconds is None else lock_timeout_seconds
        ):
            raise SessionBusy(
                f"session {session_id!r}: another turn held its lock past {lock_timeout_seconds}s"
            )
        try:
            live_manifest = reg._manifests.get(session_id)
            if live_manifest is None:
                raise SessionEndedMidTurn(
                    f"session {session_id!r} vanished before the turn started"
                )
            if live_manifest.status == SessionStatus.ENDED:
                live_manifest = reg.update_status(session_id, SessionStatus.PARKED)
            record_root = Path(live_manifest.record_root)
            if resume_event_builder is not None:
                effective_resume_event = resume_event_builder(live_manifest, record_root)
            else:
                if resume_event is None:
                    raise ValueError("turn_sync: pass either resume_event or resume_event_builder")
                effective_resume_event = resume_event
            from . import UserMessage
            from .vocabulary import CONTINUED_SLASH_SOURCE

            record_state, torn_cause = _record_state(record_root)
            if record_state == "torn":
                if torn_cause is None:
                    raise RuntimeError("_record_state reported a torn record without its cause")
                reg.update_status(session_id, SessionStatus.INTERRUPTED)
                raise TornRecordOnResume(session_id, record_root, torn_cause)
            is_fresh_record = record_state == "empty"
            if is_fresh_record:
                if not isinstance(effective_resume_event, UserMessage):
                    raise FreshSessionRequiresUserMessage(
                        f"session {session_id!r} has no record yet; the first-turn "
                        f"resume event must be a UserMessage (got "
                        f"{type(effective_resume_event).__name__!r})"
                    )
                factory = reg._session_topology_factory(live_manifest, effective_resume_event)
            else:
                factory = reg._session_topology_factory(live_manifest, None)
            reg.update_status(session_id, SessionStatus.RUNNING)
            turn_handle = TurnHandle()
            turn_handle.record_root_key = record_root_key(record_root)
            reg._running_handles[session_id] = turn_handle
            try:
                if is_fresh_record:
                    result = _run_run_sync(
                        factory,
                        record_root,
                        timeout_seconds=timeout_seconds,
                        handle_out=turn_handle,
                    )
                else:
                    result = _run_resume_sync(
                        factory,
                        record_root,
                        effective_resume_event,
                        timeout_seconds=timeout_seconds,
                        handle_out=turn_handle,
                    )
            except (RecordGapError, CRCMismatchError) as exc:
                reg.update_status(session_id, SessionStatus.INTERRUPTED)
                raise TornRecordOnResume(session_id, record_root, exc) from exc
            except BaseException:
                reg._next_turn_index.pop(session_id, None)
                try:
                    reg.update_status(session_id, _scan_record_status(record_root))
                except Exception:  # noqa: BLE001, S110 — never mask the turn's own failure
                    pass
                raise
            finally:
                reg._running_handles.pop(session_id, None)
            status_str = getattr(result, "status", "paused")
            if status_str == RunStatus.FINALISED:
                new_status: SessionStatus = SessionStatus.ENDED
            elif status_str == RunStatus.FAILED:
                new_status = SessionStatus.INTERRUPTED
            else:
                new_status = SessionStatus.PARKED
            updated = reg.update_status(session_id, new_status)
            if isinstance(effective_resume_event, UserMessage) and (
                effective_resume_event.slash_source != CONTINUED_SLASH_SOURCE
            ):
                reg.advance_turn_index(session_id)
            if new_status == SessionStatus.ENDED:
                _stop_background_tasks(self._reg, session_id, "its session ended")
            return updated, record_root
        finally:
            threading_lock.release()

    def try_enqueue_turn(self, session_id: str) -> tuple[bool, int]:
        reg = self._reg
        with reg._queue_depth_lock:
            depth = reg._queue_depths.get(session_id, 0)
            if depth >= reg._turn_queue_cap:
                return False, reg._turn_queue_cap
            reg._queue_depths[session_id] = depth + 1
            return True, depth + 1

    def dequeue_turn(self, session_id: str) -> None:
        reg = self._reg
        with reg._queue_depth_lock:
            new_depth = reg._queue_depths.get(session_id, 0) - 1
            if new_depth > 0:
                reg._queue_depths[session_id] = new_depth
            else:
                reg._queue_depths.pop(session_id, None)

    def turn_queue_cap(self) -> int:
        return self._reg._turn_queue_cap

    def next_turn_index(self, session_id: str) -> int:
        reg = self._reg
        cached = reg._next_turn_index.get(session_id)
        if cached is not None:
            return cached
        manifest = reg._manifests.get(session_id)
        value = _next_turn_index_from_record(Path(manifest.record_root)) if manifest else 0
        reg._next_turn_index[session_id] = value
        return value

    def advance_turn_index(self, session_id: str) -> None:
        reg = self._reg
        reg._next_turn_index[session_id] = reg.next_turn_index(session_id) + 1

    def interrupt(
        self,
        session_id: str,
        *,
        tier: str = "hard",
        record_root: str | None = None,
    ) -> dict[str, Any] | None:
        import concurrent.futures

        reg = self._reg
        if tier not in ("soft", "hard"):
            raise ValueError(f"tier must be 'soft' or 'hard', got {tier!r}")
        handle = reg._running_handles.get(session_id)
        if handle is None:
            return None
        loop = handle.loop
        parent_runtime = handle.runtime
        if loop is None or parent_runtime is None:
            if record_root is None:
                handle.pending = (session_id, tier)
                if handle.loop is not None and handle.runtime is not None:
                    _schedule_cancel(session_id, handle.runtime, handle.loop, tier)
                return dict(PENDING_INTERRUPT)
            return None
        if record_root is not None:
            child_handle = reg.running_handle_at(record_root)
            if child_handle is None:
                return None
            child_runtime = child_handle.runtime
            if child_runtime is None:
                return None
            runtime = child_runtime
            loop = child_runtime.loop
            if loop is None:
                return None
        else:
            runtime = parent_runtime

        fut = _schedule_cancel(session_id, runtime, loop, tier, record_root)
        if fut is None:
            return None
        try:
            return fut.result(timeout=1.0)
        except concurrent.futures.TimeoutError:
            return dict(PENDING_INTERRUPT)


class SessionRegistry:
    def __init__(
        self,
        base: Path | None = None,
        *,
        session_topology_factory: SessionTopologyFactory | None = None,
        turn_queue_cap: int = 4,
        auto_boot: bool = True,
    ) -> None:
        self._base = Path(base) if base is not None else _sessions_base_default()
        self._by_name: dict[str, str] = {}
        self._manifests: dict[str, SessionManifest] = {}
        self._turn_queue_cap = int(turn_queue_cap)
        self._queue_depths: dict[str, int] = {}
        self._queue_depth_lock = threading.Lock()
        self._running_handles: dict[str, TurnHandle] = {}
        self._next_turn_index: dict[str, int] = {}
        self._turn_threading_locks: dict[str, threading.Lock] = {}
        self._manifest_write_lock = threading.Lock()
        self._session_topology_factory: SessionTopologyFactory | None = session_topology_factory
        self.channels = McpChannels()
        self._on_session_end: list[Callable[[str, str], None]] = []
        self._names = _SessionNameIndex(self)
        self._store = _SessionManifestStore(self)
        self._turns = _SessionTurnDispatcher(self)
        self._base.mkdir(parents=True, exist_ok=True)
        if auto_boot:
            try:
                self.boot_scan()
            except OSError as exc:
                import warnings

                warnings.warn(
                    f"SessionRegistry(base={self._base!r}): auto-boot scan failed "
                    f"({type(exc).__name__}: {exc}). The in-memory catalog is "
                    "empty; call `.boot_scan()` explicitly once the underlying "
                    "issue is resolved. Pass `auto_boot=False` to suppress this "
                    "path and take manual control of hydration timing.",
                    stacklevel=2,
                )

    def boot_scan(self) -> list[str]:
        return self._names.boot_scan()

    def create(
        self,
        *,
        session_id: str,
        name: str | None,
        driver: str,
        workspace: str,
        workspace_shape: str,
        bundle: str | None,
        seed: str,
        role: str = "default",
        tools: tuple[str, ...] | None = None,
        composite_of: str | None = None,
        created_at: float | None = None,
        driver_params: dict[str, Any] | None = None,
        length: str | None = None,
        tone: str | None = None,
        branch: str | None = None,
        handoff: str | None = None,
        continued_session: str | None = None,
        make_repository: bool = True,
    ) -> SessionManifest:
        return self._names.create(
            session_id=session_id,
            name=name,
            driver=driver,
            workspace=workspace,
            workspace_shape=workspace_shape,
            bundle=bundle,
            seed=seed,
            role=role,
            tools=tools,
            composite_of=composite_of,
            created_at=created_at,
            driver_params=driver_params,
            length=length,
            tone=tone,
            branch=branch,
            handoff=handoff,
            continued_session=continued_session,
            make_repository=make_repository,
        )

    def set_name(self, session_id: str, name: str) -> SessionManifest:
        return self._names.set_name(session_id, name)

    def by_name(self, name: str) -> str | None:
        return self._names.by_name(name)

    def get(self, session_id: str) -> SessionManifest | None:
        return self._names.get(session_id)

    def list_all(self) -> list[SessionManifest]:
        return self._names.list_all()

    def list_children(self, parent_id: str) -> list[SessionManifest]:
        return self._names.list_children(parent_id)

    def descendants(self, parent_id: str) -> list[SessionManifest]:
        return self._names.descendants(parent_id)

    def has_session_dir(self, session_id: str) -> bool:
        return self._names.has_session_dir(session_id)

    def delete(self, session_id: str) -> SessionManifest:
        return self._names.delete(session_id)

    def _read_by_name_index(self) -> dict[str, str]:
        return self._names._read_by_name_index()

    def _write_by_name_index(self) -> None:
        self._names._write_by_name_index()

    def set_tools(self, session_id: str, tools: tuple[str, ...] | None) -> SessionManifest:
        return self._store.set_tools(session_id, tools)

    def set_per_turn(self, session_id: str, per_turn: str) -> SessionManifest:
        return self._store.set_per_turn(session_id, per_turn)

    def set_driver_params(self, session_id: str, params: dict[str, Any] | None) -> SessionManifest:
        return self._store.set_driver_params(session_id, params)

    def set_bundle(self, session_id: str, bundle: str | None) -> SessionManifest:
        return self._store.set_bundle(session_id, bundle)

    def set_controls(
        self,
        session_id: str,
        *,
        length: str | None,
        tone: str | None,
        handoff: str | None = None,
    ) -> SessionManifest:
        return self._store.set_controls(session_id, length=length, tone=tone, handoff=handoff)

    def set_language(self, session_id: str, language: bool) -> SessionManifest:
        return self._store.set_language(session_id, language)

    def set_driver(self, session_id: str, driver: str) -> SessionManifest:
        return self._store.set_driver(session_id, driver)

    def append_event(
        self, session_id: str, event: Any, *, timeout_seconds: float = 30.0
    ) -> dict[str, Any]:
        return self._store.append_event(session_id, event, timeout_seconds=timeout_seconds)

    def update_status(self, session_id: str, status: SessionStatus) -> SessionManifest:
        return self._store.update_status(session_id, status)

    def _update_manifest(self, session_id: str, **fields: Any) -> SessionManifest:
        return self._store._update_manifest(session_id, **fields)

    def turn_sync(
        self,
        session_id: str,
        resume_event: Any = None,
        *,
        timeout_seconds: float | None = None,
        resume_event_builder: Callable[[SessionManifest, Path], Any] | None = None,
        lock_timeout_seconds: float | None = None,
    ) -> tuple[SessionManifest, Path]:
        return self._turns.turn_sync(
            session_id,
            resume_event,
            timeout_seconds=timeout_seconds,
            resume_event_builder=resume_event_builder,
            lock_timeout_seconds=lock_timeout_seconds,
        )

    def try_enqueue_turn(self, session_id: str) -> tuple[bool, int]:
        return self._turns.try_enqueue_turn(session_id)

    def dequeue_turn(self, session_id: str) -> None:
        self._turns.dequeue_turn(session_id)

    def turn_queue_cap(self) -> int:
        return self._turns.turn_queue_cap()

    def next_turn_index(self, session_id: str) -> int:
        return self._turns.next_turn_index(session_id)

    def running_handle_at(self, record_root: str | Path) -> TurnHandle | None:
        key = record_root_key(record_root)
        for handle in list(self._running_handles.values()):
            if handle.record_root_key == key:
                return handle
        return None

    def advance_turn_index(self, session_id: str) -> None:
        self._turns.advance_turn_index(session_id)

    def interrupt(
        self,
        session_id: str,
        *,
        tier: str = "hard",
        record_root: str | None = None,
    ) -> dict[str, Any] | None:
        return self._turns.interrupt(session_id, tier=tier, record_root=record_root)

    def register_on_session_end(self, callback: Callable[[str, str], None]) -> None:
        self._on_session_end.append(callback)


def _record_state(record_root: Path) -> tuple[str, BaseException | None]:
    if not record_root.exists():
        return ("empty", None)
    if read_first_envelope(record_root) is not None:
        return ("has_envelopes", None)
    try:
        has_any = any(True for _ in read_record(record_root))
    except Exception as exc:  # noqa: BLE001 — reclassify below as torn
        return ("torn", exc)
    return ("has_envelopes" if has_any else "empty", None)


def _stop_background_tasks(reg: "SessionRegistry", session_id: str, because: str) -> None:
    for callback in reg._on_session_end:
        callback(session_id, because)


def _cancel_step(
    session_id: str,
    runtime: Any,
    tier: str,
    record_root: str | None,
    fut: "concurrent.futures.Future[dict[str, Any] | None]",
) -> Callable[[], None]:

    def _do_cancel() -> None:
        try:
            live_model = None
            live_tool = None
            for inst, kind in list(runtime.live_instances().items()):
                if kind == "model" and live_model is None:
                    live_model = inst
                elif kind == "tool" and live_tool is None:
                    live_tool = inst
            caller = (
                f"daemon:interrupt-{tier}@{record_root}"
                if record_root
                else f"daemon:interrupt-{tier}"
            )
            if live_model is not None:
                ref = runtime.cancel_producer(live_model, cause="external", caller=caller)
                fut.set_result(ref)
                return
            if live_tool is not None:
                if tier == "hard":
                    ref = runtime.cancel_producer(live_tool, cause="external", caller=caller)
                    fut.set_result(ref)
                    return
                from . import InterruptRequested

                runtime.inject_event(
                    InterruptRequested(
                        session_id=session_id,
                        tier="soft",
                        source=caller,
                    )
                )
                fut.set_result({"kind": "signal", "instance": "soft", "parent": None})
                return
            fut.set_result(None)
        except Exception as exc:  # noqa: BLE001 — carry to the caller thread
            fut.set_exception(exc)

    return _do_cancel


def _schedule_cancel(
    session_id: str,
    runtime: Any,
    loop: asyncio.AbstractEventLoop,
    tier: str,
    record_root: str | None = None,
) -> "concurrent.futures.Future[dict[str, Any] | None] | None":
    fut: concurrent.futures.Future[dict[str, Any] | None] = concurrent.futures.Future()
    try:
        loop.call_soon_threadsafe(_cancel_step(session_id, runtime, tier, record_root, fut))
    except RuntimeError:
        return None
    return fut


_STOP_GRACE_S = 10.0


def _stop_timed_out_turn(handle: TurnHandle | None, done: threading.Event) -> None:
    if handle is None or handle.loop is None:
        return
    loop, task, runtime = handle.loop, handle.task, handle.runtime

    def _cancel_live() -> None:
        if runtime is None:
            return
        for instance in list(runtime.live_instances()):
            runtime.cancel_producer(instance, cause="timeout", caller="turn_sync:timeout")

    try:
        loop.call_soon_threadsafe(_cancel_live)
    except RuntimeError:
        return
    if done.wait(_STOP_GRACE_S):
        return
    if task is not None:
        try:
            loop.call_soon_threadsafe(task.cancel)
        except RuntimeError:
            return
        done.wait(_STOP_GRACE_S)


def _run_run_sync(
    factory: "Topology",
    record_root: Path,
    *,
    timeout_seconds: float | None,
    handle_out: TurnHandle | None = None,
) -> Any:
    box: dict[str, Any] = {}
    ready = threading.Event()
    done = threading.Event()

    def worker() -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            runtime = Runtime(record_root, persistent=True)
            task = loop.create_task(runtime.run(factory, name="session"))
            if handle_out is not None:
                handle_out.loop = loop
                handle_out.task = task
                handle_out.runtime = runtime
                if handle_out.pending is not None:
                    pending_sid, pending_tier = handle_out.pending
                    _schedule_cancel(pending_sid, runtime, loop, pending_tier)
            ready.set()
            box["result"] = loop.run_until_complete(task)
        except asyncio.CancelledError:
            box["cancelled"] = True
        except Exception as exc:  # noqa: BLE001 — carried to caller thread
            box["error"] = exc
        finally:
            loop.close()
            done.set()

    threading.Thread(target=worker, daemon=True).start()
    if not done.wait(timeout_seconds):
        ready.wait(1.0)
        _stop_timed_out_turn(handle_out, done)
        raise TimeoutError(
            f"SessionRegistry.turn_sync: run against {record_root} exceeded "
            f"{timeout_seconds}s and was cancelled"
        )
    if box.get("cancelled"):
        raise TimeoutError(f"run against {record_root} was cancelled")
    if "error" in box:
        raise box["error"]
    return box["result"]


def _run_resume_sync(
    factory: "Topology",
    record_root: Path,
    resume_event: Any,
    *,
    timeout_seconds: float | None,
    handle_out: TurnHandle | None = None,
) -> Any:
    box: dict[str, Any] = {}
    ready = threading.Event()
    done = threading.Event()

    def worker() -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            runtime = Runtime(record_root, persistent=True)
            task = loop.create_task(runtime.resume(factory, resume_event=resume_event))
            if handle_out is not None:
                handle_out.loop = loop
                handle_out.task = task
                handle_out.runtime = runtime
                if handle_out.pending is not None:
                    pending_sid, pending_tier = handle_out.pending
                    _schedule_cancel(pending_sid, runtime, loop, pending_tier)
            ready.set()
            box["result"] = loop.run_until_complete(task)
        except asyncio.CancelledError:
            box["cancelled"] = True
        except Exception as exc:  # noqa: BLE001 — carried to caller thread; NOT BaseException so KeyboardInterrupt / SystemExit propagate to main
            box["error"] = exc
        finally:
            loop.close()
            done.set()

    threading.Thread(target=worker, daemon=True).start()
    if not done.wait(timeout_seconds):
        ready.wait(1.0)
        _stop_timed_out_turn(handle_out, done)
        raise TimeoutError(
            f"SessionRegistry.turn_sync: resume against {record_root} exceeded "
            f"{timeout_seconds}s and was cancelled"
        )
    if box.get("cancelled"):
        raise TimeoutError(f"resume against {record_root} was cancelled")
    if "error" in box:
        raise box["error"]
    return box["result"]


class _FlockedIndex:
    def __init__(self, index_path: Path, lock_path: Path) -> None:
        self._index_path = index_path
        self._lock_path = lock_path
        self._index: dict[str, str] = {}
        self._lock_fp: Any = None

    def __enter__(self) -> dict[str, str]:
        self._lock_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock_fp = self._lock_path.open("a", encoding="utf-8")
        fcntl.flock(self._lock_fp.fileno(), fcntl.LOCK_EX)
        if self._index_path.exists():
            try:
                with self._index_path.open("r", encoding="utf-8") as fp:
                    data = json.load(fp)
                if isinstance(data, dict):
                    self._index = {str(k): str(v) for k, v in data.items()}
            except (OSError, json.JSONDecodeError):
                self._index = {}
        return self._index

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        try:
            if exc is None:
                _atomic_write_json(self._index_path, dict(self._index))
        finally:
            fcntl.flock(self._lock_fp.fileno(), fcntl.LOCK_UN)
            self._lock_fp.close()


def _flocked(index_path: Path) -> _FlockedIndex:
    lock_path = index_path.parent / _BY_NAME_LOCK_FILENAME
    return _FlockedIndex(index_path=index_path, lock_path=lock_path)


def _scan_record_status(record_root: Path) -> SessionStatus:
    if not record_root.exists():
        return SessionStatus.PARKED
    if has_torn_tail(record_root):
        return SessionStatus.INTERRUPTED
    try:
        envelopes = list(read_record(record_root))
    except Exception:  # noqa: BLE001 — a corrupt record is a real state, not a crash
        return SessionStatus.INTERRUPTED
    if not envelopes:
        return SessionStatus.INTERRUPTED
    last = envelopes[-1]
    kind = last.get("kind", "")
    if kind == RUN_FINALISED:
        return SessionStatus.ENDED
    if kind == TERMINATION_MATCHED:
        payload = last.get("payload") or {}
        if (
            isinstance(payload, dict)
            and payload.get("decision") == Decision.PAUSE_AWAIT_INPUT.value
        ):
            return SessionStatus.PARKED
    return SessionStatus.INTERRUPTED


def _next_turn_index_from_record(record_root: Path) -> int:
    from .structs import UserMessage
    from .vocabulary import CONTINUED_SLASH_SOURCE

    if not record_root.exists():
        return 0
    live = 0
    try:
        for env in read_record(record_root, resolve_blobs=False):
            if env.get("kind") == UserMessage.__name__:
                payload = resolve_blob_payload(env.get("payload") or {}, record_root)
                if not (
                    isinstance(payload, dict)
                    and payload.get("slash_source") == CONTINUED_SLASH_SOURCE
                ):
                    live += 1
    except Exception:  # noqa: BLE001, S110 — mid-write record or torn tail: the messages read so far are counted; boot_scan sees the state one step later.
        pass
    return live


def _manifest_to_dict(m: SessionManifest) -> dict[str, Any]:
    from .vocabulary import Control

    return {
        "session_id": m.session_id,
        "name": m.name,
        "created_at": m.created_at,
        "driver": m.driver,
        "workspace": m.workspace,
        "workspace_shape": m.workspace_shape,
        "record_root": m.record_root,
        "status": m.status,
        "bundle": m.bundle,
        "seed": m.seed,
        "tools": list(m.tools) if m.tools is not None else None,
        "role": m.role,
        "per_turn": m.per_turn,
        "composite_of": m.composite_of,
        "driver_params": dict(m.driver_params) if m.driver_params is not None else None,
        Control.LENGTH: m.length,
        Control.TONE: m.tone,
        Control.HANDOFF: m.handoff,
        "language": m.language,
        **({"continued_session": m.continued_session} if m.continued_session is not None else {}),
    }


_VALID_STATUS: frozenset[str] = frozenset(
    (SessionStatus.RUNNING, SessionStatus.PARKED, SessionStatus.INTERRUPTED, SessionStatus.ENDED)
)


def _manifest_from_dict(d: dict[str, Any]) -> SessionManifest:
    from .vocabulary import Control

    status_raw = str(d["status"])
    if status_raw not in _VALID_STATUS:
        raise ValueError(
            f"manifest status={status_raw!r} not in {sorted(_VALID_STATUS)}; manifest is corrupt"
        )
    tools_raw = d.get("tools")
    tools: tuple[str, ...] | None
    if tools_raw is None:
        tools = None
    elif isinstance(tools_raw, (list, tuple)):
        tools = tuple(str(t) for t in tools_raw)
    else:
        raise ValueError(f"manifest tools={tools_raw!r} must be a list of strings or absent")
    return SessionManifest(
        session_id=str(d["session_id"]),
        name=d.get("name") if d.get("name") is not None else None,
        created_at=float(d["created_at"]),
        driver=str(d["driver"]),
        workspace=str(d["workspace"]),
        workspace_shape=str(d["workspace_shape"]),
        record_root=str(d["record_root"]),
        status=status_raw,  # type: ignore[arg-type]
        bundle=d.get("bundle") if d.get("bundle") is not None else None,
        seed=str(d["seed"]),
        tools=tools,
        role=str(d.get("role") or "default"),
        per_turn=str(d.get("per_turn") or ""),
        composite_of=d.get("composite_of") if d.get("composite_of") is not None else None,
        driver_params=(dict(d["driver_params"]) if d.get("driver_params") is not None else None),
        length=str(d[Control.LENGTH]) if d.get(Control.LENGTH) is not None else None,
        tone=str(d[Control.TONE]) if d.get(Control.TONE) is not None else None,
        handoff=str(d[Control.HANDOFF]) if d.get(Control.HANDOFF) is not None else None,
        language=bool(d.get("language", True)),
        continued_session=(
            str(d["continued_session"]) if d.get("continued_session") is not None else None
        ),
    )


def _replace(m: SessionManifest, **kwargs: Any) -> SessionManifest:
    data = _manifest_to_dict(m)
    data.update(kwargs)
    return _manifest_from_dict(data)


def scan_record_status(record_root: Path) -> SessionStatus:
    return _scan_record_status(record_root)


def manifest_from_dict(d: dict[str, Any]) -> SessionManifest:
    return _manifest_from_dict(d)


__all__ = [
    "FreshSessionRequiresUserMessage",
    "NameCollision",
    "SessionBusy",
    "SessionEndedMidTurn",
    "SessionManifest",
    "SessionRegistry",
    "SessionStatus",
    "SessionTopologyFactory",
    "TornRecordOnResume",
    "manifest_from_dict",
    "scan_record_status",
]
