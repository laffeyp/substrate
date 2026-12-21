# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Measures how a provider limits its rate by calling it at rising concurrency and writing a CSV.

Usage, with the settings below in the environment:
    uv run python scripts/probe_provider_rate_limit.py

SUBSTRATE_PROBE_MODEL       the model to call, such as deepseek-v4-pro:cloud (required)
OLLAMA_API_KEY              the key sent with each call (required)
OLLAMA_HOST                 the base URL (default https://ollama.com)
SUBSTRATE_PROBE_N_STEPS     the numbers of concurrent workers to try (default 1,2,3,5,8,10)
SUBSTRATE_PROBE_N_MAX       steps above this number are skipped (default 10)
SUBSTRATE_PROBE_DURATION_S  seconds spent at each step (default 30)
SUBSTRATE_PROBE_OUT         the CSV to write
                            (default process/probes/<unix time>_probe_<model>.csv)

The CSV has one row per call: its status code, its time, the Retry-After and x-ratelimit headers,
and the first 1000 characters of the body.
"""

from __future__ import annotations

import asyncio
import csv
import os
import sys
import time
from collections import Counter
from collections.abc import Mapping
from pathlib import Path

import httpx
from msgspec import Struct
from msgspec.structs import astuple

PROMPT = "Write the number 1 in one word."
CALL_TIMEOUT_S = 60.0
BODY_CHARACTERS = 1000
FAILED = -1


class Settings:
    def __init__(
        self,
        *,
        model: str,
        largest_step: int,
        seconds_per_step: float,
        steps: list[int],
        host: str,
        key: str,
        out: Path,
    ) -> None:
        self._model = model
        self._largest_step = largest_step
        self._seconds_per_step = seconds_per_step
        self._steps = steps
        self._host = host
        self._key = key
        self._out = out

    @property
    def model(self) -> str:
        return self._model

    @property
    def largest_step(self) -> int:
        return self._largest_step

    @property
    def seconds_per_step(self) -> float:
        return self._seconds_per_step

    @property
    def steps(self) -> list[int]:
        return self._steps

    @property
    def host(self) -> str:
        return self._host

    @property
    def key(self) -> str:
        return self._key

    @property
    def out(self) -> Path:
        return self._out

    @classmethod
    def from_environment(cls, environment: Mapping[str, str]) -> Settings:
        def read(name: str, default: str | None = None) -> str:
            value = environment.get(name, default)
            if value is None:
                raise SystemExit(f"required env var missing: {name}")
            return value

        model = read("SUBSTRATE_PROBE_MODEL")
        file_name = f"{int(time.time())}_probe_{model.replace(':', '_').replace('/', '_')}.csv"
        steps = read("SUBSTRATE_PROBE_N_STEPS", "1,2,3,5,8,10").split(",")
        return cls(
            model=model,
            largest_step=int(read("SUBSTRATE_PROBE_N_MAX", "10")),
            seconds_per_step=float(read("SUBSTRATE_PROBE_DURATION_S", "30")),
            steps=[int(step.strip()) for step in steps],
            host=read("OLLAMA_HOST", "https://ollama.com"),
            key=read("OLLAMA_API_KEY"),
            out=Path(read("SUBSTRATE_PROBE_OUT", f"process/probes/{file_name}")),
        )


class Reply:
    def __init__(
        self,
        status_code: int,
        body_head: str,
        *,
        retry_after: str = "",
        x_ratelimit_remaining: str = "",
        x_ratelimit_reset: str = "",
        x_ratelimit_limit: str = "",
        error_kind: str = "",
    ) -> None:
        self._status_code = status_code
        self._body_head = body_head
        self._retry_after = retry_after
        self._x_ratelimit_remaining = x_ratelimit_remaining
        self._x_ratelimit_reset = x_ratelimit_reset
        self._x_ratelimit_limit = x_ratelimit_limit
        self._error_kind = error_kind

    @property
    def status_code(self) -> int:
        return self._status_code

    @property
    def body_head(self) -> str:
        return self._body_head

    @property
    def retry_after(self) -> str:
        return self._retry_after

    @property
    def x_ratelimit_remaining(self) -> str:
        return self._x_ratelimit_remaining

    @property
    def x_ratelimit_reset(self) -> str:
        return self._x_ratelimit_reset

    @property
    def x_ratelimit_limit(self) -> str:
        return self._x_ratelimit_limit

    @property
    def error_kind(self) -> str:
        return self._error_kind


class Call(Struct, frozen=True):
    concurrency_n: int
    worker_id: int
    attempt_n: int
    t_offset_ms: int
    status_code: int
    wall_ms: int
    retry_after: str
    x_ratelimit_remaining: str
    x_ratelimit_reset: str
    x_ratelimit_limit: str
    error_kind: str
    body_head: str


def _say(text: str, end: str = "\n") -> None:
    print(text, end=end, flush=True, file=sys.stderr)


def _milliseconds_since(moment: float) -> int:
    return int((time.monotonic() - moment) * 1000)


async def _ask(client: httpx.AsyncClient, settings: Settings) -> Reply:
    try:
        response = await client.post(
            "/api/chat",
            json={
                "model": settings.model,
                "messages": [{"role": "user", "content": PROMPT}],
                "stream": False,
            },
            headers={"Authorization": f"Bearer {settings.key}"},
            timeout=CALL_TIMEOUT_S,
        )
    except httpx.HTTPError as error:
        return Reply(FAILED, str(error)[:BODY_CHARACTERS], error_kind=type(error).__name__)
    return Reply(
        status_code=response.status_code,
        body_head=response.text[:BODY_CHARACTERS].replace("\n", " "),
        retry_after=response.headers.get("Retry-After", ""),
        x_ratelimit_remaining=response.headers.get("x-ratelimit-remaining", ""),
        x_ratelimit_reset=response.headers.get("x-ratelimit-reset", ""),
        x_ratelimit_limit=response.headers.get("x-ratelimit-limit", ""),
    )


class Step:
    def __init__(
        self, client: httpx.AsyncClient, settings: Settings, workers: int, started: float
    ) -> None:
        self._client = client
        self._settings = settings
        self._workers = workers
        self._started = started

    async def calls(self) -> list[Call]:
        completed: asyncio.Queue[Call] = asyncio.Queue()
        async with asyncio.TaskGroup() as group:
            for number in range(self._workers):
                group.create_task(self._work(number, completed))
        return [completed.get_nowait() for _ in range(completed.qsize())]

    async def _work(self, worker: int, completed: asyncio.Queue[Call]) -> None:
        attempt = 0
        while time.monotonic() - self._started < self._settings.seconds_per_step:
            attempt += 1
            completed.put_nowait(await self._call(worker, attempt))

    async def _call(self, worker: int, attempt: int) -> Call:
        asked = time.monotonic()
        reply = await _ask(self._client, self._settings)
        wall_ms = _milliseconds_since(asked)
        offset_ms = _milliseconds_since(self._started)
        return Call(
            concurrency_n=self._workers,
            worker_id=worker,
            attempt_n=attempt,
            t_offset_ms=offset_ms,
            wall_ms=wall_ms,
            status_code=reply.status_code,
            body_head=reply.body_head,
            retry_after=reply.retry_after,
            x_ratelimit_remaining=reply.x_ratelimit_remaining,
            x_ratelimit_reset=reply.x_ratelimit_reset,
            x_ratelimit_limit=reply.x_ratelimit_limit,
            error_kind=reply.error_kind,
        )


def _counted(calls: list[Call]) -> str:
    codes = Counter(call.status_code for call in calls)
    other = len(calls) - codes[200] - codes[429] - codes[503]
    return (
        f"{len(calls)} calls ({codes[200]} 200 / {codes[429]} 429 / {codes[503]} 503 / "
        f"{other} other)"
    )


async def _probe(settings: Settings) -> list[Call]:
    made: list[Call] = []
    for workers in settings.steps:
        if workers > settings.largest_step:
            _say(f"  skipping n={workers} (exceeds N_MAX={settings.largest_step})")
            continue
        _say(f"  concurrency={workers:>2d} for {settings.seconds_per_step}s ...", end=" ")
        started = time.monotonic()
        async with httpx.AsyncClient(base_url=settings.host) as client:
            calls = await Step(client, settings, workers, started).calls()
        _say(_counted(calls))
        made += calls
    return made


def _write(calls: list[Call], out: Path) -> None:
    with out.open("w", newline="") as file:
        rows = csv.writer(file)
        rows.writerow(Call.__struct_fields__)
        rows.writerows(astuple(call) for call in calls)


def main() -> None:
    settings = Settings.from_environment(os.environ)
    settings.out.parent.mkdir(parents=True, exist_ok=True)
    _say(f"probing {settings.model} against {settings.host}")
    _say(f"concurrency ladder: {settings.steps}")
    _say(f"duration per step: {settings.seconds_per_step}s")
    _say(f"output: {settings.out}")
    _say("---")

    calls = asyncio.run(_probe(settings))
    _write(calls, settings.out)

    denied = sum(1 for call in calls if call.status_code in (429, 503))
    percent = 100.0 * denied / len(calls) if calls else 0.0
    _say(f"\nwrote {len(calls)} rows to {settings.out}")
    _say(
        f"summary: {denied}/{len(calls)} calls denied ({percent:.1f}%) "
        f"across concurrency ladder {settings.steps}"
    )


if __name__ == "__main__":
    main()
