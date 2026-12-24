# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Pulls the Docker image of each SWE-bench instance before a run, and tells each pull on stderr."""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
import time
from collections.abc import Mapping, Sequence

from research.scripts.utils import Instance
from research.swebench.solver.docker_test_runner import instance_image


async def prepull_images(instances: Sequence[Instance], concurrency: int) -> None:
    images = sorted({instance_image(instance["instance_id"]) for instance in instances})
    print(f"pre-pulling {len(images)} unique instance images...", flush=True)
    gate = asyncio.Semaphore(min(concurrency, 4))

    async def pull(image: str) -> str:
        requested = time.monotonic()
        _emit_stderr_event("image_pull", "ImageRequested", {"image": image})
        try:
            async with gate:
                pulled = await asyncio.to_thread(_docker_pull, image)
        except Exception as error:  # noqa: BLE001 — one image's boundary: a failed pull is told, and the rest go on
            return f"  pull error: {error!r}"
        return _tell_pull(image, pulled, wall_ms=int((time.monotonic() - requested) * 1000))

    async with asyncio.TaskGroup() as group:
        pulls = [group.create_task(pull(image)) for image in images]
    for finished in pulls:
        print(finished.result(), flush=True)


def _docker_pull(image: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["docker", "pull", "--platform", "linux/amd64", image],
        capture_output=True,
        text=True,
        timeout=1800,
    )


def _tell_pull(image: str, pulled: subprocess.CompletedProcess[str], *, wall_ms: int) -> str:
    told: dict[str, object] = {"image": image, "wall_ms": wall_ms}
    if pulled.returncode == 0:
        _emit_stderr_event("image_pull", "ImagePulled", told)
    else:
        told["returncode"] = pulled.returncode
        told["stderr_tail"] = pulled.stderr[-400:]
        _emit_stderr_event("image_pull", "ImageMissing", told)
    return f"  {image}: rc={pulled.returncode}"


def _emit_stderr_event(boundary: str, kind: str, payload: Mapping[str, object]) -> None:
    event = {"t": time.time(), "kind": kind, "boundary": boundary, "payload": payload}
    line = json.dumps(event, sort_keys=True, separators=(",", ":"))
    print(line, file=sys.stderr, flush=True)
