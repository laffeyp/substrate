# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import os
from collections.abc import AsyncIterator, Awaitable
from pathlib import Path
from typing import Any

from ..model_call import ModelRequest, ModelResponse, ModelUsage, joined_prompt


class CommandLineResponder:
    """A Responder backed by ANY command-line model or agent — Claude Code (`claude -p`), Gemini
    (`gemini -p`), or any CLI that takes a prompt and prints a reply. `respond(request)` runs the
    command over an async subprocess (the prompt on stdin, K348), captures stdout as the reply, and
    fails LOUD on a non-zero exit or empty output — never a silent stub. It has no native
    tool-calling, so Substrate's tool loop drives the tools via the text
    convention (describe the tools, parse the model's JSON tool call): even a plain prompt->text CLI
    becomes a tool-using agent ON substrate. `arespond` uses an async subprocess so the call is
    cancellable and Producers overlap, matching OllamaResponder's concurrency contract."""

    def __init__(
        self,
        command: list[str],
        *,
        timeout: float | None = None,
        name: str | None = None,
        cwd: Path | str | None = None,
        system_flag: list[str] | None = None,
        env: dict[str, str] | None = None,
        stream_format: str | None = None,
        stream_flags: list[str] | None = None,
    ) -> None:
        if not command:
            raise ValueError(
                "CommandLineResponder needs a non-empty command, e.g. ['claude', '-p']"
            )
        self._command = list(command)
        self._timeout = timeout
        self.name = name or command[0]
        # The directory the CLI runs in. A CLI agent reads and writes relative to it; with none
        # set it runs wherever the caller runs.
        self._cwd = cwd
        # The flag that carries system text (`["--system-prompt"]` for claude). None: the CLI has
        # no system channel, and callers prefix the system text to the prompt.
        self._system_flag = list(system_flag) if system_flag is not None else None
        # Variables set for the subprocess, over the caller's own environment
        # (U120: `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=1` for claude).
        self._env = dict(env) if env else None
        # A harness CLI asked for its event stream. With a format set, every call runs with
        # `stream_flags` and reads the stream line by line, so the harness's own tool calls reach
        # the record; `stream_parsers.py` holds one parser per format.
        if stream_format is not None:
            from .stream_parsers import STREAM_FORMATS

            if stream_format not in STREAM_FORMATS:
                raise ValueError(f"unknown stream format {stream_format!r}")
        self._stream_format = stream_format
        self._stream_flags = list(stream_flags or [])

    @property
    def stream_format(self) -> str | None:
        """The harness stream this CLI prints, or None for plain text."""
        return self._stream_format

    @property
    def command(self) -> tuple[str, ...]:
        """The argv before the system text and prompt."""
        return tuple(self._command)

    def _subprocess_env(self) -> dict[str, str] | None:
        if self._env is None:
            return None
        return {**os.environ, **self._env}

    @property
    def system_channel(self) -> bool:
        """Whether this CLI takes system text through its own flag."""
        return self._system_flag is not None

    def at(self, cwd: Path | str) -> CommandLineResponder:
        """The same CLI, run in `cwd`. A new instance: a cached responder keeps its own directory
        (a delegated child runs in its own workspace)."""
        return CommandLineResponder(
            self._command,
            timeout=self._timeout,
            name=self.name,
            cwd=cwd,
            system_flag=self._system_flag,
            env=self._env,
            stream_format=self._stream_format,
            stream_flags=self._stream_flags,
        )

    def _spawnable(self, argv: list[str]) -> list[str]:
        """`argv`, once its program and working folder are known to exist. A
        missing one otherwise surfaces as the spawn's bare `FileNotFoundError`, which a record
        renders without the path and which never says which of the two was missing."""
        import errno
        import shutil

        # The three-argument form keeps errno and `filename`; str() reads "[Errno 2] <text>:
        # '<path>'".
        if self._cwd is not None and not Path(self._cwd).is_dir():
            raise FileNotFoundError(
                errno.ENOENT,
                f"CommandLineResponder({self.name}): working folder does not exist",
                str(self._cwd),
            )
        program = argv[0]
        env = self._subprocess_env() or os.environ
        if os.sep not in program and shutil.which(program, path=env.get("PATH")) is None:
            raise FileNotFoundError(
                errno.ENOENT,
                f"CommandLineResponder({self.name}): program not found on PATH",
                program,
            )
        return argv

    def _call(self, prompt: str, system: str) -> tuple[list[str], str]:
        """One call's command line and the text for its standard input. The prompt goes on
        standard input, which `claude -p`, `codex exec` and `cursor-agent -p` all read when no
        prompt is on the command line (K348; before, it was the last argument, and macOS refuses an
        argument list past ARG_MAX, 1,048,576 bytes shared with the environment). With a flag, the
        system text goes through it, empty or not, so the CLI never falls back to a system prompt
        of its own (`claude --system-prompt ""` leaves Claude with none, measured 2026-10-10);
        without one, it heads the prompt. A streaming CLI's flags follow its command."""
        base = [*self._command, *self._stream_flags]
        if self._system_flag is not None:
            return [*base, *self._system_flag, system], prompt
        return base, (f"{system}\n\n{prompt}" if system else prompt)

    def _reply_from_stream(self, stdout: str) -> str:
        """A streaming CLI's reply, read from its whole stdout at once (the sync path)."""
        from .stream_parsers import parser_for

        if self._stream_format is None:
            raise RuntimeError(f"CommandLineResponder({self.name}) has no stream format")
        parser = parser_for(self._stream_format)
        for line in stdout.splitlines():
            parser.feed(line)
        if not parser.final_text:
            raise RuntimeError(f"CommandLineResponder({self.name}) produced no reply in its stream")
        return parser.final_text

    async def astream(self, prompt: str, *, system: str = "") -> AsyncIterator[Any]:
        """One call of a streaming CLI, item by item: each tool call and result as the harness
        reports it, its token counts, and last its reply (`harness_streams.StreamReply`).
        Cancellable like `arespond`: a cancel kills the CLI's process group."""
        import asyncio as _asyncio
        import signal as _signal

        from .stream_parsers import StreamReply, parser_for

        if self._stream_format is None:
            raise RuntimeError(f"CommandLineResponder({self.name}) has no stream format")
        parser = parser_for(self._stream_format)
        argv, stdin_text = self._call(prompt, system)
        proc = await _asyncio.create_subprocess_exec(
            *self._spawnable(argv),
            stdin=_asyncio.subprocess.PIPE,  # the prompt, written below (K348)
            stdout=_asyncio.subprocess.PIPE,
            stderr=_asyncio.subprocess.PIPE,
            cwd=self._cwd,
            env=self._subprocess_env(),
            start_new_session=True,  # own process group: a kill reaches the agent's children
            limit=16 * 1024 * 1024,  # one stream line can hold a whole file the harness read
        )
        if proc.stdout is None or proc.stderr is None:  # both are PIPE above
            raise RuntimeError(f"CommandLineResponder({self.name}) has no output pipes")
        stderr_task = _asyncio.ensure_future(proc.stderr.read())  # a full stderr pipe would block
        writer_task: _asyncio.Task[None] | None = None
        if proc.stdin is not None:
            pipe = proc.stdin

            async def _feed() -> None:
                # Written beside the stdout read, so neither pipe waits on the other.
                try:
                    pipe.write(stdin_text.encode("utf-8"))
                    await pipe.drain()
                except (BrokenPipeError, ConnectionResetError):
                    pass
                finally:
                    pipe.close()

            writer_task = _asyncio.ensure_future(_feed())
        loop = _asyncio.get_running_loop()
        deadline = None if self._timeout is None else loop.time() + self._timeout

        async def _within(awaitable: Awaitable[Any]) -> Any:
            remaining = None if deadline is None else deadline - loop.time()
            return await _asyncio.wait_for(awaitable, remaining)

        tail: list[str] = []
        finished = False
        try:
            while True:
                raw = await _within(proc.stdout.readline())
                if not raw:
                    break
                line = raw.decode("utf-8", "replace")
                tail = (tail + [line.strip()])[-5:]
                for item in parser.feed(line):
                    yield item
            await _within(proc.wait())
            stderr = (await _within(stderr_task)).decode("utf-8", "replace").strip()
            finished = True
        except (TimeoutError, _asyncio.TimeoutError):
            raise RuntimeError(
                f"CommandLineResponder({self.name}) timed out after {self._timeout}s"
            ) from None
        finally:
            if not finished:
                try:
                    os.killpg(proc.pid, _signal.SIGKILL)
                except (ProcessLookupError, PermissionError):
                    pass
                stderr_task.cancel()
                try:
                    await proc.wait()
                except _asyncio.CancelledError:
                    pass
            if writer_task is not None:
                if not finished:
                    writer_task.cancel()
                try:
                    await writer_task
                except _asyncio.CancelledError:
                    pass
        if proc.returncode != 0:
            raise RuntimeError(
                f"CommandLineResponder({self.name}) exit {proc.returncode}: "
                f"{(stderr or ' '.join(tail)).strip()[:300]}"
            )
        if not parser.final_text:
            raise RuntimeError(f"CommandLineResponder({self.name}) produced no reply in its stream")
        yield StreamReply(parser.final_text)

    async def arespond(self, prompt: str, *, system: str = "") -> str:
        """Async, cancellable call over an asyncio subprocess (the path `respond` uses).
        A streaming CLI's reply is the stream's final text."""
        import asyncio as _asyncio

        if self._stream_format is not None:
            from .stream_parsers import StreamReply

            async for item in self.astream(prompt, system=system):
                if isinstance(item, StreamReply):
                    return item.text
            raise RuntimeError(f"CommandLineResponder({self.name}) produced no reply in its stream")
        import signal as _signal

        argv, stdin_text = self._call(prompt, system)
        proc = await _asyncio.create_subprocess_exec(
            *self._spawnable(argv),
            stdin=_asyncio.subprocess.PIPE,  # the prompt, through `communicate` (K348)
            stdout=_asyncio.subprocess.PIPE,
            stderr=_asyncio.subprocess.PIPE,
            cwd=self._cwd,
            env=self._subprocess_env(),
            start_new_session=True,  # own process group: a kill reaches the agent's children
        )
        stdin_bytes = stdin_text.encode("utf-8")

        async def _kill_group() -> None:
            try:
                os.killpg(proc.pid, _signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
            # reap the child. Unwaited, it stayed a zombie and its pipe transports
            # open until garbage collection (ResourceWarning in the kernel suite).
            try:
                await proc.wait()
            except _asyncio.CancelledError:
                pass

        try:
            stdout, stderr = await _asyncio.wait_for(
                proc.communicate(stdin_bytes), timeout=self._timeout
            )
        except (TimeoutError, _asyncio.TimeoutError):
            await _kill_group()
            raise RuntimeError(
                f"CommandLineResponder({self.name}) timed out after {self._timeout}s"
            ) from None
        except _asyncio.CancelledError:
            # the user's interrupt cancels this call. Before, only a timeout
            # killed the process, so an interrupted CLI agent kept running (and editing files)
            # after the turn had parked.
            await _kill_group()
            raise
        if proc.returncode != 0:
            raise RuntimeError(
                f"CommandLineResponder({self.name}) exit {proc.returncode}: "
                # `claude -p` prints some failures ("Not logged in") on stdout, not stderr
                f"{(stderr or stdout).decode('utf-8', 'replace').strip()[:300]}"
            )
        out = stdout.decode("utf-8", "replace").strip()
        if not out:
            raise RuntimeError(f"CommandLineResponder({self.name}) produced no output")
        return out

    async def respond(self, request: ModelRequest) -> ModelResponse:
        """The one model-call seam. `CommandLineResponder` has no provider accounting, so this
        inlines the cancellable CLI call and derives a word-count `ModelUsage` with model =
        `type(self).__name__`.
        The text routes through `arespond`: with a system channel the system text rides its own flag
        (`arespond(prompt, system=system)`), without one it folds into the prompt via
        `joined_prompt`. The stand-in usage counts the same strings regardless of which branch
        served the text — prompt_tokens = `len(joined_prompt(request.system,
        request.prompt).split())`, completion_tokens = `len(text.split())`, `wall_ms=0`,
        `estimated=True`."""
        if request.system and self.system_channel:
            text = await self.arespond(request.prompt, system=request.system)
        else:
            text = await self.arespond(joined_prompt(request.system, request.prompt))
        usage = ModelUsage(
            model=type(self).__name__,
            prompt_tokens=len(joined_prompt(request.system, request.prompt).split()),
            completion_tokens=len(text.split()),
            wall_ms=0,
            estimated=True,  # word-count stand-in, not provider truth — marked in the data
        )
        return ModelResponse(text=text, usage=usage)
