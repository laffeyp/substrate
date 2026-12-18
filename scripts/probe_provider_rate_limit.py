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
from pathlib import Path

import httpx


def _env(name: str, default: str | None = None) -> str:
    v = os.environ.get(name, default)
    if v is None:
        raise SystemExit(f"required env var missing: {name}")
    return v


MODEL = _env("SUBSTRATE_PROBE_MODEL")
N_MAX = int(_env("SUBSTRATE_PROBE_N_MAX", "10"))
DURATION_S = float(_env("SUBSTRATE_PROBE_DURATION_S", "30"))
N_STEPS = [int(s.strip()) for s in _env("SUBSTRATE_PROBE_N_STEPS", "1,2,3,5,8,10").split(",")]
OLLAMA_HOST = _env("OLLAMA_HOST", "https://ollama.com")
OLLAMA_API_KEY = _env("OLLAMA_API_KEY")
OUT_PATH = Path(
    _env(
        "SUBSTRATE_PROBE_OUT",
        f"process/probes/{int(time.time())}_probe_{MODEL.replace(':', '_').replace('/', '_')}.csv",
    )
)

_PROMPT = "Write the number 1 in one word."


async def _one_call(
    client: httpx.AsyncClient, attempt_n: int, worker_id: int, started_at: float
) -> dict[str, object]:
    started = time.monotonic()
    try:
        r = await client.post(
            "/api/chat",
            json={
                "model": MODEL,
                "messages": [{"role": "user", "content": _PROMPT}],
                "stream": False,
            },
            headers={"Authorization": f"Bearer {OLLAMA_API_KEY}"},
            timeout=60.0,
        )
        wall_ms = int((time.monotonic() - started) * 1000)
        return {
            "attempt_n": attempt_n,
            "worker_id": worker_id,
            "t_offset_ms": int((time.monotonic() - started_at) * 1000),
            "status_code": r.status_code,
            "wall_ms": wall_ms,
            "retry_after": r.headers.get("Retry-After", ""),
            "x_ratelimit_remaining": r.headers.get("x-ratelimit-remaining", ""),
            "x_ratelimit_reset": r.headers.get("x-ratelimit-reset", ""),
            "x_ratelimit_limit": r.headers.get("x-ratelimit-limit", ""),
            "body_head": r.text[:1000].replace("\n", " ")[:1000],
            "error_kind": "",
        }
    except httpx.HTTPError as exc:
        wall_ms = int((time.monotonic() - started) * 1000)
        return {
            "attempt_n": attempt_n,
            "worker_id": worker_id,
            "t_offset_ms": int((time.monotonic() - started_at) * 1000),
            "status_code": -1,
            "wall_ms": wall_ms,
            "retry_after": "",
            "x_ratelimit_remaining": "",
            "x_ratelimit_reset": "",
            "x_ratelimit_limit": "",
            "body_head": str(exc)[:1000],
            "error_kind": type(exc).__name__,
        }


async def _worker(
    client: httpx.AsyncClient,
    worker_id: int,
    started_at: float,
    duration_s: float,
    rows: list[dict[str, object]],
    concurrency_n: int,
) -> None:
    attempt = 0
    while (time.monotonic() - started_at) < duration_s:
        attempt += 1
        row = await _one_call(client, attempt, worker_id, started_at)
        row["concurrency_n"] = concurrency_n
        rows.append(row)


async def _run_at_concurrency(n: int, duration_s: float) -> list[dict[str, object]]:
    print(
        f"  concurrency={n:>2d} for {duration_s}s ...",
        end=" ",
        flush=True,
        file=sys.stderr,
    )
    rows: list[dict[str, object]] = []
    started_at = time.monotonic()
    async with httpx.AsyncClient(base_url=OLLAMA_HOST) as client:
        workers = [_worker(client, i, started_at, duration_s, rows, n) for i in range(n)]
        await asyncio.gather(*workers)
    n_ok = sum(1 for r in rows if r["status_code"] == 200)
    n_429 = sum(1 for r in rows if r["status_code"] == 429)
    n_503 = sum(1 for r in rows if r["status_code"] == 503)
    n_other = len(rows) - n_ok - n_429 - n_503
    print(
        f"{len(rows)} calls ({n_ok} 200 / {n_429} 429 / {n_503} 503 / {n_other} other)",
        flush=True,
        file=sys.stderr,
    )
    return rows


async def _main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    print(
        f"probing {MODEL} against {OLLAMA_HOST}",
        flush=True,
        file=sys.stderr,
    )
    print(f"concurrency ladder: {N_STEPS}", flush=True, file=sys.stderr)
    print(f"duration per step: {DURATION_S}s", flush=True, file=sys.stderr)
    print(f"output: {OUT_PATH}", flush=True, file=sys.stderr)
    print("---", flush=True, file=sys.stderr)

    all_rows: list[dict[str, object]] = []
    for n in N_STEPS:
        if n > N_MAX:
            print(f"  skipping n={n} (exceeds N_MAX={N_MAX})", flush=True, file=sys.stderr)
            continue
        all_rows.extend(await _run_at_concurrency(n, DURATION_S))

    fields = [
        "concurrency_n",
        "worker_id",
        "attempt_n",
        "t_offset_ms",
        "status_code",
        "wall_ms",
        "retry_after",
        "x_ratelimit_remaining",
        "x_ratelimit_reset",
        "x_ratelimit_limit",
        "error_kind",
        "body_head",
    ]
    with OUT_PATH.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        for row in all_rows:
            w.writerow({k: row.get(k, "") for k in fields})

    print(
        f"\nwrote {len(all_rows)} rows to {OUT_PATH}",
        flush=True,
        file=sys.stderr,
    )
    denied = sum(1 for r in all_rows if r["status_code"] in (429, 503))
    total = len(all_rows)
    print(
        f"summary: {denied}/{total} calls denied ({(100.0 * denied / total) if total else 0.0:.1f}%) "
        f"across concurrency ladder {N_STEPS}",
        flush=True,
        file=sys.stderr,
    )


if __name__ == "__main__":
    asyncio.run(_main())
