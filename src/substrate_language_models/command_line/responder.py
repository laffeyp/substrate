# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Responder that runs a model's command-line program and reads the reply it prints."""

from __future__ import annotations

import asyncio
import errno
import os
import shutil
import signal
from asyncio.subprocess import PIPE, Process
from collections import deque
from collections.abc import AsyncIterator, Awaitable
from contextlib import asynccontextmanager, suppress
from pathlib import Path

from ..model_call import ModelRequest, ModelResponse, ModelUsage, joined_prompt
from .stream_parsers import STREAM_FORMATS, StreamItem, StreamReply, parser_for

_LONGEST_LINE_BYTES = 16 * 1024 * 1024
_LINES_KEPT_FOR_AN_ERROR = 5
_LONGEST_ERROR = 300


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
        return base, joined_prompt(system, prompt)

    @asynccontextmanager
    async def _running(self, argv: list[str]) -> AsyncIterator[Process]:
        process = await asyncio.create_subprocess_exec(
            *self._spawnable(argv),
            stdin=PIPE,
            stdout=PIPE,
            stderr=PIPE,
            cwd=self._cwd,
            env=self._subprocess_env(),
            start_new_session=True,
            limit=_LONGEST_LINE_BYTES,
        )
        try:
            yield process
        except TimeoutError as error:
            await _kill_group(process)
            raise RuntimeError(
                f"CommandLineResponder({self.name}) timed out after {self._timeout}s"
            ) from error
        except BaseException:
            await _kill_group(process)
            raise

    def _refuse_failed(self, process: Process, said: str) -> None:
        if process.returncode != 0:
            raise RuntimeError(
                f"CommandLineResponder({self.name}) exit {process.returncode}: "
                f"{said.strip()[:_LONGEST_ERROR]}"
            )

    async def astream(self, prompt: str, *, system: str = "") -> AsyncIterator[StreamItem]:
        if self._stream_format is None:
            raise RuntimeError(f"CommandLineResponder({self.name}) has no stream format")
        parser = parser_for(self._stream_format)
        argv, stdin_text = self._call(prompt, system)
        given = stdin_text.encode()
        last_lines: deque[str] = deque(maxlen=_LINES_KEPT_FOR_AN_ERROR)
        async with self._running(argv) as process:
            if process.stdin is None or process.stdout is None or process.stderr is None:
                raise RuntimeError(f"CommandLineResponder({self.name}) has no pipes")
            deadline = self._deadline()
            feeding = asyncio.create_task(_feed(process.stdin, given))
            complaint = asyncio.create_task(process.stderr.read())
            try:
                while raw := await _within(deadline, process.stdout.readline()):
                    line = _decoded(raw)
                    last_lines.append(line.strip())
                    for item in parser.feed(line):
                        yield item
                await _within(deadline, process.wait())
                complained = _decoded(await _within(deadline, complaint)).strip()
            finally:
                await _end(feeding, complaint)
        self._refuse_failed(process, complained or " ".join(last_lines))
        if not parser.final_text:
            raise RuntimeError(f"CommandLineResponder({self.name}) produced no reply in its stream")
        yield StreamReply(parser.final_text)

    def _deadline(self) -> float | None:
        if self._timeout is None:
            return None
        return asyncio.get_running_loop().time() + self._timeout

    async def arespond(self, prompt: str, *, system: str = "") -> str:
        if self._stream_format is None:
            return await self._printed_reply(prompt, system)
        async for item in self.astream(prompt, system=system):
            if isinstance(item, StreamReply):
                return item.text
        raise RuntimeError(f"CommandLineResponder({self.name}) produced no reply in its stream")

    async def _printed_reply(self, prompt: str, system: str) -> str:
        argv, stdin_text = self._call(prompt, system)
        given = stdin_text.encode()
        async with self._running(argv) as process:
            async with asyncio.timeout(self._timeout):
                stdout, stderr = await process.communicate(given)
        self._refuse_failed(process, _decoded(stderr or stdout))
        reply = _decoded(stdout).strip()
        if not reply:
            raise RuntimeError(f"CommandLineResponder({self.name}) produced no output")
        return reply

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


def _decoded(output: bytes) -> str:
    return output.decode("utf-8", "replace")


async def _within[T](deadline: float | None, awaitable: Awaitable[T]) -> T:
    left = None if deadline is None else deadline - asyncio.get_running_loop().time()
    return await asyncio.wait_for(awaitable, left)


async def _feed(pipe: asyncio.StreamWriter, given: bytes) -> None:
    try:
        with suppress(BrokenPipeError, ConnectionResetError):
            pipe.write(given)
            await pipe.drain()
    finally:
        pipe.close()


async def _end(*tasks: asyncio.Task[None] | asyncio.Task[bytes]) -> None:
    for task in tasks:
        task.cancel()
    results = await asyncio.gather(*tasks, return_exceptions=True)
    errors = [
        result
        for result in results
        if isinstance(result, BaseException) and not isinstance(result, asyncio.CancelledError)
    ]
    if len(errors) == 1:
        raise errors[0]
    if errors:
        raise BaseExceptionGroup("Command-line stream tasks failed", errors)


async def _kill_group(process: Process) -> None:
    with suppress(ProcessLookupError, PermissionError):
        os.killpg(process.pid, signal.SIGKILL)
    await process.communicate()
