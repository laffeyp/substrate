# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import os
from collections.abc import AsyncIterator, Awaitable
from pathlib import Path
from typing import Any

from ..model_call import ModelRequest, ModelResponse, ModelUsage, joined_prompt


class CommandLineResponder:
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
        self._cwd = cwd
        self._system_flag = list(system_flag) if system_flag is not None else None
        self._env = dict(env) if env else None
        if stream_format is not None:
            from .stream_parsers import STREAM_FORMATS

            if stream_format not in STREAM_FORMATS:
                raise ValueError(f"unknown stream format {stream_format!r}")
        self._stream_format = stream_format
        self._stream_flags = list(stream_flags or [])

    @property
    def stream_format(self) -> str | None:
        return self._stream_format

    @property
    def command(self) -> tuple[str, ...]:
        return tuple(self._command)

    def _subprocess_env(self) -> dict[str, str] | None:
        if self._env is None:
            return None
        return {**os.environ, **self._env}

    @property
    def system_channel(self) -> bool:
        return self._system_flag is not None

    def at(self, cwd: Path | str) -> CommandLineResponder:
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
        import errno
        import shutil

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
        base = [*self._command, *self._stream_flags]
        if self._system_flag is not None:
            return [*base, *self._system_flag, system], prompt
        return base, (f"{system}\n\n{prompt}" if system else prompt)

    def _reply_from_stream(self, stdout: str) -> str:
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
        import asyncio as _asyncio
        import signal as _signal

        from .stream_parsers import StreamReply, parser_for

        if self._stream_format is None:
            raise RuntimeError(f"CommandLineResponder({self.name}) has no stream format")
        parser = parser_for(self._stream_format)
        argv, stdin_text = self._call(prompt, system)
        proc = await _asyncio.create_subprocess_exec(
            *self._spawnable(argv),
            stdin=_asyncio.subprocess.PIPE,
            stdout=_asyncio.subprocess.PIPE,
            stderr=_asyncio.subprocess.PIPE,
            cwd=self._cwd,
            env=self._subprocess_env(),
            start_new_session=True,
            limit=16 * 1024 * 1024,
        )
        if proc.stdout is None or proc.stderr is None:
            raise RuntimeError(f"CommandLineResponder({self.name}) has no output pipes")
        stderr_task = _asyncio.ensure_future(proc.stderr.read())
        writer_task: _asyncio.Task[None] | None = None
        if proc.stdin is not None:
            pipe = proc.stdin

            async def _feed() -> None:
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
            stdin=_asyncio.subprocess.PIPE,
            stdout=_asyncio.subprocess.PIPE,
            stderr=_asyncio.subprocess.PIPE,
            cwd=self._cwd,
            env=self._subprocess_env(),
            start_new_session=True,
        )
        stdin_bytes = stdin_text.encode("utf-8")

        async def _kill_group() -> None:
            try:
                os.killpg(proc.pid, _signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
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
            await _kill_group()
            raise
        if proc.returncode != 0:
            raise RuntimeError(
                f"CommandLineResponder({self.name}) exit {proc.returncode}: "
                f"{(stderr or stdout).decode('utf-8', 'replace').strip()[:300]}"
            )
        out = stdout.decode("utf-8", "replace").strip()
        if not out:
            raise RuntimeError(f"CommandLineResponder({self.name}) produced no output")
        return out

    async def respond(self, request: ModelRequest) -> ModelResponse:
        if request.system and self.system_channel:
            text = await self.arespond(request.prompt, system=request.system)
        else:
            text = await self.arespond(joined_prompt(request.system, request.prompt))
        usage = ModelUsage(
            model=type(self).__name__,
            prompt_tokens=len(joined_prompt(request.system, request.prompt).split()),
            completion_tokens=len(text.split()),
            wall_ms=0,
            estimated=True,
        )
        return ModelResponse(text=text, usage=usage)
