# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`substrate chat`: the REPL, SSE streaming and the slash router."""

from __future__ import annotations

import os
from enum import StrEnum
from pathlib import Path
from typing import Any

import click

from substrate.kernel.kinds import RUN_FINALISED
from substrate.kernel.log.record_reader import read_record
from substrate.record_views.narration import narrate
from substrate.replay import assert_replayable
from substrate.topologies.tool_loop import FINAL_ANSWER
from substrate.session.structs import MODEL_REPLY
from substrate.session.registry import SessionStatus
from substrate.topologies.tool_loop import TOOL_CALL
from substrate.topologies.tool_loop import TOOL_RESULT
from substrate import topologies as bundled
from substrate.cli import _daemon as daemon_client
from . import main
from ._common import (
    EXIT_CONFIG,
    EXIT_OK,
    _defaults,
    _err,
)
from .daemon import _ensure_daemon_running


class ListTarget(StrEnum):
    """CLI `/list <target>` — the four valid target values. argv validates via `ListTarget(raw)` at the top of the /list handler
    and dispatches on enum members downstream. `ListTarget(bad)` raises
    `ValueError` naming the offending string; the /list handler catches
    and prints the CLI-facing error."""

    SESSIONS = "sessions"
    TOPOLOGIES = "topologies"
    RECORDS = "records"
    APPLICATIONS = "applications"


class SlashCommand(StrEnum):
    """The nine slash names the REPL router accepts. Drift-grooming
    2026-09-02: each `if slash == "/..."` comparison in `_slash_route`
    now references a member instead of a raw string literal, matching
    the closed-set-of-strings pattern sprints 070–073 established for
    session vocabulary, workspace shape, and driver family. `/exit` is
    the only slash the router does NOT swallow — it returns False so the
    REPL sends the literal `"/exit"` string as a UserMessage; the
    daemon's end-on-exit trigger routes it to SessionEnded{user_exit}."""

    # `/exit` matches session/vocabulary.py::END_ON_EXIT_SENTINEL — the
    # trigger predicate the session topology fires on. F-API-6 keeps
    # substrate.cli off substrate.topologies, so the literal lives in
    # both places; test_cli_slash_221.py pins the pair equal at CI so a
    # rename on one side trips the gate.
    EXIT = "/exit"
    HELP = "/help"
    MODEL = "/model"
    TOOLS = "/tools"
    CONTEXT = "/context"
    INSPECT = "/inspect"
    LIST = "/list"
    REPLAY = "/replay"
    RUN = "/run"


# ── piece D REPL loop + SSE streaming during a blocked turn ─────


def _readline_with_interrupt(prompt: str = "> ") -> str:
    """Cooked-mode readline. Raises `EOFError` on Ctrl+D and lets
    `KeyboardInterrupt` propagate on Ctrl+C. Python's built-in `input()`
    already delivers both signals; wrapped here so the REPL loop reads as
    "readline that surfaces the two exits."
    """
    return input(prompt)


def _render_stream_line(env: dict[str, Any], *, verbose: bool = False) -> None:
    """Format one record envelope for the REPL's stderr stream.

    ModelReply text prints to stdout as it lands (the assistant's voice).
    ToolCall renders as `→ tool(args)`; ToolResult as `← ok (N bytes)` or
    `← FAIL: <error>`. `substrate.*` events are suppressed unless `verbose`
    is set. FinalAnswer is skipped — its text has already streamed as
    ModelReply, and re-emitting it would duplicate.
    """
    import json as _json

    kind = str(env.get("kind", ""))
    payload = env.get("payload") or {}
    if not isinstance(payload, dict):
        return
    if kind == MODEL_REPLY:
        text = str(payload.get("text", ""))
        if text:
            click.echo(text)
    elif kind == FINAL_ANSWER:
        return  # already streamed via ModelReply
    elif kind == TOOL_CALL:
        tool_name = str(payload.get("tool", "?"))
        args = payload.get("args", [])
        args_str = ", ".join(repr(a) for a in args) if isinstance(args, list) else str(args)
        _err.print(f"→ {tool_name}({args_str})")
    elif kind == TOOL_RESULT:
        ok = bool(payload.get("ok", True))
        if ok:
            output = payload.get("output", "")
            try:
                size = len(_json.dumps(output))
            except (TypeError, ValueError):
                size = len(str(output))
            _err.print(f"← ok ({size} bytes)")
        else:
            _err.print(f"← FAIL: {payload.get('error', 'unknown')}")
    elif kind.startswith("substrate.") and verbose:
        _err.print(f"[substrate] {kind}")


def _sse_stream(session_id: str, stop_event: Any, *, verbose: bool = False) -> None:
    """Background thread body: open `GET /api/session/<id>/events?since_seq=-1`
    against the daemon and format each frame via `_render_stream_line`. The
    thread exits when `stop_event` is set, when the daemon writes
    `substrate.RunFinalised`, or on any transport error. Uses `read1(N)` so
    a partial SSE frame does not block past its bytes."""
    import json as _json

    try:
        conn = daemon_client.connect(timeout=None)
        conn.request("GET", f"/api/session/{session_id}/events?since_seq=-1")
        resp = conn.getresponse()
    except Exception:  # noqa: BLE001 — daemon dropped; end the stream quietly
        return
    buf = b""
    try:
        while not stop_event.is_set():
            try:
                chunk = resp.read1(65536)
            except Exception:  # noqa: BLE001 — connection dropped mid-read
                break
            if not chunk:
                break
            buf += chunk
            while b"\n\n" in buf:
                block, buf = buf.split(b"\n\n", 1)
                for line in block.splitlines():
                    if not line.startswith(b"data: "):
                        continue
                    raw = line[len(b"data: ") :]
                    try:
                        env = _json.loads(raw)
                    except ValueError:
                        continue
                    _render_stream_line(env, verbose=verbose)
                    if str(env.get("kind", "")) == RUN_FINALISED:
                        stop_event.set()
                        return
    finally:
        # Connection already torn by the daemon or by network — the close is
        # a cleanup, not a state-changing operation. Swallow OSError only so
        # a secondary failure never masks whatever raised in the try body.
        try:
            resp.close()
            conn.close()
        except OSError:
            pass


# ── piece D slash-command router (nine slashes per §6 table) ────

_SLASH_HELP = """slashes (piece D ):
  /exit                       end the session (fires SessionEnded{user_exit})
  /model <name>               PATCH the session's driver; persists across parks
  /tools <a,b,c>              PATCH the session's tool allow-list; persists
  /context <lo-hi> [--kind K] attach a parent-record slice to the next turn
  /inspect <record> [--filter K]  narrate a record locally (narrate)
  /list [records|topologies|sessions|applications]  list resources
  /replay <record>            replay a record locally (assert_replayable)
  /run <app> [args]           run an application topology as a sibling
  /help                       print this list
"""


def _slash_route(
    line: str,
    session: dict[str, Any],
    pending_context: dict[str, Any],
) -> bool:
    """Route one input line. Returns True if the line was a slash the router
    handled (and the REPL should skip the daemon.turn call); False if not a
    slash or an unknown slash (the REPL treats it as user text). `/exit` is
    the ONLY slash the router does NOT swallow — it returns False so the REPL
    sends the literal `"/exit"` string as a UserMessage; the daemon's
    end-on-exit trigger fires the SessionEnded{user_exit}.

    `pending_context` is the mutable dict the REPL keeps across turns; a
    `/context` slash stores here and the next `/turn` call reads + clears it.
    """

    stripped = line.strip()
    if not stripped.startswith("/"):
        return False

    parts = stripped.split()
    slash = parts[0]
    args = parts[1:]
    sid = str(session["session_id"])

    if slash == SlashCommand.EXIT:
        # Only slash the model observes: return False so the REPL sends it
        # as a UserMessage. The daemon's `end-on-exit` trigger routes it
        # to SessionEnded{user_exit}.
        return False

    if slash == SlashCommand.HELP:
        _err.print(_SLASH_HELP)
        return True

    if slash == SlashCommand.MODEL:
        if len(args) != 1:
            _err.print("[repl] /model requires exactly one driver name")
            return True
        try:
            daemon_client.patch_session(sid, driver=args[0])
            _err.print(f"[repl] driver → {args[0]} (next turn)")
        except daemon_client.DaemonError as exc:
            _err.print(f"[repl] /model failed: HTTP {exc.status}: {exc.body}")
        return True

    if slash == SlashCommand.TOOLS:
        if len(args) != 1:
            _err.print(
                "[repl] /tools requires a comma-separated list, e.g. `/tools read_file,grep`"
            )
            return True
        tool_list = [t.strip() for t in args[0].split(",") if t.strip()]
        try:
            daemon_client.patch_session(sid, tools=tool_list)
            _err.print(f"[repl] tools → {tool_list} (next turn)")
        except daemon_client.DaemonError as exc:
            _err.print(f"[repl] /tools failed: HTTP {exc.status}: {exc.body}")
        return True

    if slash == SlashCommand.CONTEXT:
        if not args:
            _err.print("[repl] /context <lo-hi> [--kind K]")
            return True
        try:
            lo_hi = args[0]
            if "-" not in lo_hi:
                raise ValueError("range must be <lo>-<hi>")
            lo_s, hi_s = lo_hi.split("-", 1)
            lo, hi = int(lo_s), int(hi_s)
        except ValueError as exc:
            _err.print(f"[repl] /context range parse failed: {exc}")
            return True
        kinds: list[str] = []
        if "--kind" in args:
            i = args.index("--kind")
            if i + 1 < len(args):
                kinds = [args[i + 1]]
        pending_context.clear()
        pending_context["parent_seq_range"] = [lo, hi]
        pending_context["kinds"] = kinds
        _err.print(f"[repl] context pending: seq {lo}..{hi}" + (f" kinds={kinds}" if kinds else ""))
        return True

    if slash == SlashCommand.INSPECT:
        if not args:
            _err.print("[repl] /inspect <record-path>")
            return True
        try:
            record_path = Path(args[0])
            for line_out in narrate(read_record(record_path)):
                _err.print(str(line_out))
        except Exception as exc:  # noqa: BLE001 — surface as a repl message
            _err.print(f"[repl] /inspect failed: {type(exc).__name__}: {exc}")
        return True

    if slash == SlashCommand.LIST:
        raw_target = args[0] if args else ListTarget.SESSIONS.value
        try:
            target = ListTarget(raw_target)
        except ValueError:
            _err.print(
                f"[repl] /list {raw_target}: unknown target; "
                f"valid targets: {[t.value for t in ListTarget]}"
            )
            return True
        if target is ListTarget.SESSIONS:
            try:
                data = daemon_client.list_sessions()
                for bucket, entries in data.items():
                    for entry in entries:
                        _err.print(
                            f"[{bucket}] {entry.get('name') or entry['session_id']} "
                            f"({entry['driver']})"
                        )
            except daemon_client.DaemonError as exc:
                _err.print(f"[repl] /list failed: HTTP {exc.status}")
        elif target is ListTarget.TOPOLOGIES:
            # The bundled registry is optional; if it fails, list what is
            # already registered via `get_topology`'s registry side.
            try:
                bundled_mod = bundled
                names = getattr(bundled_mod, "names", None)
                if callable(names):
                    for n in names():
                        _err.print(n)
                else:
                    _err.print("[repl] /list topologies: bundled registry has no names()")
            except Exception as exc:  # noqa: BLE001 — importlib on a caller-supplied bundle path can raise anything the bundle's __init__ does; the router's job is to surface, not classify.
                _err.print(f"[repl] /list topologies failed: {type(exc).__name__}: {exc}")
        elif target is ListTarget.RECORDS:
            _err.print("[repl] /list records — reads the record dir; not implemented yet")
        elif target is ListTarget.APPLICATIONS:
            _err.print(
                "[repl] /list applications — GET /api/applications is a piece-E endpoint; "
                "not yet shipped"
            )
        # No else — ListTarget's four members exhaust the space; validator
        # above rejects any other argv value at the boundary.
        return True

    if slash == SlashCommand.REPLAY:
        if not args:
            _err.print("[repl] /replay <record-path>")
            return True
        try:
            assert_replayable(Path(args[0]), "3a")
            _err.print(f"[repl] {args[0]}: byte-identical replay at Level-3(a)")
        except Exception as exc:  # noqa: BLE001 — assert_replayable raises AssertionError, RecordGapError, CRCMismatchError, or any I/O error; the router surfaces the class name to the REPL.
            _err.print(f"[repl] /replay failed: {type(exc).__name__}: {exc}")
        return True

    if slash == SlashCommand.RUN:
        # Drift-grooming 2026-09-02: the earlier "typed marker" pattern set
        # pending_context["_deferred"] = "run"; no downstream reader consumed
        # it, but the next real turn's context body carried the marker into
        # `daemon_client.turn(..., context={"_deferred": "run"})`, which
        # substrate-ui's `_session_turn` refused with 400 for the missing
        # parent_seq_range. The marker + refusal reached the user as a
        # cryptic HTTP 400 on the next unrelated message. The stderr hint
        # is the whole feature until piece E's POST /api/topology/<name>/run
        # ships a real endpoint.
        _err.print(
            "[repl] /run — POST /api/topology/<name>/run is a piece-E endpoint; not yet shipped."
        )
        return True

    _err.print(f"[repl] unknown slash: {slash}. Try /help.")
    return True


def _repl(session: dict[str, Any], *, verbose: bool = False) -> None:
    """The chat REPL. Main thread blocks on stdin; SSE thread streams events
    to stderr as they land.

    Sprint 220 wires:
      - SIGINT during a turn → POST /interrupt. SIGINT idle → hint + continue.
      - Ctrl+D (EOF) → POST /end{source=user_end}; session ends; REPL exits.
      - SIGHUP → exit clean; session stays parked (POSTs nothing).
      - `SUBSTRATE_SESSION` env var set before every /turn so the daemon's
        bash-tool subprocesses inherit the session identity.
    """
    import signal as _signal
    import threading as _threading

    sid = str(session["session_id"])
    label = str(session.get("name") or sid)
    stop_event = _threading.Event()
    stream_thread = _threading.Thread(
        target=_sse_stream, args=(sid, stop_event), kwargs={"verbose": verbose}, daemon=True
    )
    stream_thread.start()

    # SIGINT dispatch depends on whether a turn is in flight.
    turn_in_flight = _threading.Event()

    def _sigint_handler(_signum: int, _frame: Any) -> None:
        if turn_in_flight.is_set():
            try:
                daemon_client.interrupt(sid, max_wait_ms=3000)
            except daemon_client.DaemonError as exc:
                _err.print(f"[repl] interrupt failed: HTTP {exc.status}: {exc.body}")
            except daemon_client.DaemonNotRunning as exc:
                _err.print(f"[repl] daemon unreachable: {exc}")
        else:
            _err.print("(no turn in flight; type /exit or press Ctrl+D to end)")

    def _sighup_handler(_signum: int, _frame: Any) -> None:
        # SIGHUP: exit cleanly. Session stays parked; the daemon keeps holding
        # its manifest at "parked" and every follow-up `substrate resume <name>`
        # continues where the REPL left off.
        stop_event.set()
        _err.print(f"[repl] SIGHUP; {label} stays parked")
        raise SystemExit(EXIT_OK)

    _signal.signal(_signal.SIGINT, _sigint_handler)
    if hasattr(_signal, "SIGHUP"):
        _signal.signal(_signal.SIGHUP, _sighup_handler)

    # expose the session identity to child subprocesses (bash tool,
    # etc.). The daemon's bash tool inherits the parent env by subprocess.run
    # default; setting the var here is enough.
    os.environ["SUBSTRATE_SESSION"] = label

    # `/context` stores a slice request here; the next /turn
    # reads + clears it. Kept across turns so a client can queue several
    # context slices, one per turn, without re-typing.
    pending_context: dict[str, Any] = {}

    try:
        while True:
            try:
                line = _readline_with_interrupt("> ")
            except EOFError:
                # Ctrl+D → end the session cleanly.
                try:
                    daemon_client.end_session(sid, source="user_end")
                except daemon_client.DaemonError as exc:
                    _err.print(f"[repl] end failed: HTTP {exc.status}: {exc.body}")
                except daemon_client.DaemonNotRunning as exc:
                    _err.print(f"[repl] daemon unreachable at end: {exc}")
                break
            except KeyboardInterrupt:
                # The signal handler already ran; loop and read the next line.
                continue
            if not line.strip():
                continue
            # route slashes locally. True → the router handled it;
            # False → send the line as a UserMessage (also the /exit path,
            # so the daemon's end-on-exit trigger fires SessionEnded{user_exit}).
            if _slash_route(line, session, pending_context):
                continue
            turn_context = pending_context.copy() if pending_context else None
            pending_context.clear()
            turn_in_flight.set()
            try:
                result = daemon_client.turn(sid, line, context=turn_context)
            except daemon_client.DaemonError as exc:
                _err.print(f"[repl] turn failed: HTTP {exc.status}: {exc.body}")
                turn_in_flight.clear()
                continue
            except daemon_client.DaemonNotRunning as exc:
                _err.print(f"[repl] daemon unreachable: {exc}")
                break
            finally:
                turn_in_flight.clear()
            status = result.get("status")
            if status == SessionStatus.ENDED:
                break
    finally:
        stop_event.set()


@main.command()
@click.argument("driver", required=False)
@click.option("--name", default=None, help="name for the standing session (optional)")
@click.option("--workspace", default=None, help="workspace path (overrides config default)")
@click.option("--seed", default=None, help="seed_text for the first turn (optional)")
@click.option(
    "--verbose",
    is_flag=True,
    help="stream substrate.* lifecycle events too (default: application events only)",
)
def chat(
    driver: str | None,
    name: str | None,
    workspace: str | None,
    seed: str | None,
    verbose: bool = False,
) -> None:
    """Open a session against the daemon and drive it from a REPL. Reads
    defaults from `~/.substrate/config.toml [defaults]` for any option not
    passed. Piece D shipped the create step wires
    the REPL + SSE streaming."""

    defaults = _defaults()
    driver = driver or defaults["driver"]
    workspace_val = workspace or defaults["workspace"]
    if not workspace_val.startswith("~"):
        # A relative workspace names a directory under the CLI's cwd. The daemon refuses one: it
        # would resolve against the daemon's own cwd. A `~` path goes as written
        # so the daemon maps `~/.substrate/sandbox` into its own state root.
        workspace_val = os.path.abspath(workspace_val)  # symlinks kept, as the daemon keeps them
    _ensure_daemon_running()
    try:
        session = daemon_client.create_session(
            driver=driver,
            name=name,
            workspace=workspace_val,
            seed_text=seed,
        )
    except daemon_client.DaemonError as exc:
        _err.print(f"[config] create session failed: HTTP {exc.status}: {exc.body}")
        raise SystemExit(EXIT_CONFIG) from exc
    except daemon_client.DaemonNotRunning as exc:
        _err.print(f"[config] daemon unreachable after auto-launch: {exc}")
        raise SystemExit(EXIT_CONFIG) from exc
    click.echo(session["session_id"])
    label = session.get("name") or session["session_id"]
    _err.print(f"[session] {label} record={session['record']}")
    _repl(session, verbose=verbose)
