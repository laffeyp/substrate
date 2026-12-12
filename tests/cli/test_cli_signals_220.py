# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 220 — CLI signal handlers + SUBSTRATE_SESSION env.

The four wirings:
  - SIGINT during a turn → POST /interrupt; idle SIGINT → hint + continue.
  - Ctrl+D (EOF) → POST /end{source=user_end}; REPL exits.
  - SIGHUP → REPL exits cleanly; session stays parked.
  - SUBSTRATE_SESSION env var set before every /turn.

The tests drive the REPL against a real in-process daemon. The signal tests send the process
the real signal while the REPL runs in the main thread, where Python runs its handlers.
"""

from __future__ import annotations

import builtins
import os
import signal
from collections.abc import Iterator
from pathlib import Path

import pytest
from click.testing import CliRunner

from tests.support._ui_daemon import ui_daemon


@pytest.fixture
def daemon(tmp_path: Path):
    """Spin the daemon in-process. Point the CLI's _daemon client at its TCP."""
    from substrate.cli import _daemon

    app, srv = ui_daemon(tmp_path)

    orig_env = dict(os.environ)
    os.environ["SUBSTRATE_DAEMON_HOST"] = "127.0.0.1"
    os.environ["SUBSTRATE_DAEMON_PORT"] = str(srv.server_address[1])
    os.environ["SUBSTRATE_DAEMON_SOCK"] = "/nonexistent/socket"
    yield app, tmp_path, _daemon
    os.environ.clear()
    os.environ.update(orig_env)
    srv.shutdown()
    srv.server_close()


def test_ctrl_d_ends_session(daemon) -> None:
    """CliRunner with empty stdin: REPL enters, `input()` raises EOFError,
    the REPL sends POST /end. The session's record ends with
    `substrate.RunFinalised` and the manifest transitions to `ended`.
    """
    app, tmp_path, _daemon = daemon
    from substrate import cli

    runner = CliRunner()
    result = runner.invoke(
        cli.main,
        ["chat", "deterministic"],
        input="",  # empty stdin → EOFError on the first input() call
        catch_exceptions=False,
    )
    # Extract the created session_id from stdout (chat prints it on line 1).
    sid = result.output.splitlines()[0].strip()
    assert sid.startswith("s_")
    manifest = app.registry.get(sid)
    assert manifest is not None
    assert manifest.status == "ended"


def test_substrate_session_env_set_after_first_turn(daemon) -> None:
    """After the REPL's first turn, `os.environ["SUBSTRATE_SESSION"]` carries
    the session's name (if named) or session_id."""
    app, tmp_path, _daemon = daemon
    from substrate import cli

    runner = CliRunner()
    # Feed one line then EOF to trigger one turn + graceful end.
    _result = runner.invoke(
        cli.main,
        ["chat", "deterministic", "--name", "env-test-session"],
        input="say hi\n",
        catch_exceptions=False,
    )
    assert os.environ.get("SUBSTRATE_SESSION") == "env-test-session"


@pytest.fixture
def signal_handlers() -> Iterator[None]:
    """Put back the handlers the REPL replaces."""
    before = {number: signal.getsignal(number) for number in (signal.SIGINT, signal.SIGHUP)}
    yield
    for number, handler in before.items():
        signal.signal(number, handler)


def _type(monkeypatch: pytest.MonkeyPatch, *steps: object) -> None:
    """Feed the REPL's prompts: a string is a typed line, a signal is sent to this process and
    followed by the next step, and the end of the steps is Ctrl+D."""
    waiting = list(steps)

    def read(*_arguments: object) -> str:
        while waiting:
            step = waiting.pop(0)
            if isinstance(step, signal.Signals):
                os.kill(os.getpid(), step)
                continue
            return str(step)
        raise EOFError

    monkeypatch.setattr(builtins, "input", read)


def _interrupts(monkeypatch: pytest.MonkeyPatch, _daemon) -> list[str]:
    asked: list[str] = []
    real = _daemon.interrupt

    def interrupt(session_id: str, **options: object) -> dict:
        asked.append(session_id)
        return real(session_id, **options)

    monkeypatch.setattr(_daemon, "interrupt", interrupt)
    return asked


def test_sigint_during_a_turn_posts_an_interrupt(daemon, monkeypatch, signal_handlers) -> None:
    _app, tmp_path, _daemon = daemon
    from substrate.cli.chat import _repl

    session = _daemon.create_session(driver="deterministic", workspace=str(tmp_path))
    asked = _interrupts(monkeypatch, _daemon)
    real_turn = _daemon.turn

    def turn(*arguments: object, **options: object) -> dict:
        os.kill(os.getpid(), signal.SIGINT)
        return real_turn(*arguments, **options)

    monkeypatch.setattr(_daemon, "turn", turn)
    _type(monkeypatch, "say hi")
    _repl(session)
    assert asked == [session["session_id"]]


def test_sigint_between_turns_neither_interrupts_nor_ends(
    daemon, monkeypatch, signal_handlers
) -> None:
    app, tmp_path, _daemon = daemon
    from substrate.cli.chat import _repl

    session = _daemon.create_session(driver="deterministic", workspace=str(tmp_path))
    asked = _interrupts(monkeypatch, _daemon)
    _type(monkeypatch, signal.SIGINT, signal.SIGHUP)
    with pytest.raises(SystemExit):
        _repl(session)
    assert asked == []
    assert app.registry.get(session["session_id"]).status != "ended"


def test_sighup_exits_and_leaves_the_session_parked(daemon, monkeypatch, signal_handlers) -> None:
    app, tmp_path, _daemon = daemon
    from substrate.cli.chat import _repl

    session = _daemon.create_session(driver="deterministic", workspace=str(tmp_path))
    _type(monkeypatch, "say hi", signal.SIGHUP)
    with pytest.raises(SystemExit) as left:
        _repl(session)
    assert left.value.code == 0
    assert app.registry.get(session["session_id"]).status == "parked"
