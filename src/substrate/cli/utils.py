# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Holds what the commands share: exit codes, stderr output, module loading and event lines."""

from __future__ import annotations

import asyncio
import importlib.util
import sys
import uuid
from pathlib import Path
from typing import Any

import click
from rich.console import Console

from substrate.event.kinds import (
    INPUT_BUILD_FAILED,
    PREDICATE_QUARANTINED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    is_reserved,
)
from substrate.record.live import attach

EXIT_OK = 0
EXIT_FAILED = 1
EXIT_PAUSED = 2
EXIT_CONFIG = 64
EXIT_LOCKED = 65
EXIT_SIGINT = 130

_err = Console(stderr=True, markup=False, soft_wrap=True)


def _load_attr(spec: str) -> Any:
    if ":" not in spec:
        raise click.ClickException(f"expected path/to/module.py:attribute, got {spec!r}")
    path_str, attr_name = spec.split(":", 1)
    path = Path(path_str)
    if not path.exists():
        raise click.ClickException(f"module not found: {path}")
    mod_spec = importlib.util.spec_from_file_location(f"_substrate_mod_{uuid.uuid4().hex}", path)
    if mod_spec is None or mod_spec.loader is None:
        raise click.ClickException(f"cannot load module: {path}")
    module = importlib.util.module_from_spec(mod_spec)
    sys.modules[mod_spec.name] = module
    try:
        mod_spec.loader.exec_module(module)
    except Exception as exc:
        sys.modules.pop(mod_spec.name, None)
        raise click.ClickException(f"failed to import {path}: {type(exc).__name__}: {exc}") from exc
    if not hasattr(module, attr_name):
        raise click.ClickException(f"module {path} has no attribute {attr_name!r}")
    return getattr(module, attr_name)


FAILURE_KINDS: frozenset[str] = frozenset(
    {PRODUCER_FAILED, INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, PRODUCER_EMITTED_INVALID}
)


def _producer_label(ref: dict[str, Any] | None) -> str:
    if not isinstance(ref, dict):
        return ""
    kind = ref.get("kind", "?")
    inst = ref.get("instance")
    return f"{kind}[{inst}]" if inst else str(kind)


def _format_event_line(env: dict[str, Any]) -> str:
    seq = env.get("seq")
    kind = str(env.get("kind", ""))
    payload = env.get("payload") or {}
    ref = env.get("producer")
    bits: list[str] = []
    if ref:
        bits.append(f"producer={_producer_label(ref)}")
    if isinstance(payload, dict):
        for k, v in payload.items():
            if k in ("topology", "schemas", "baseline"):
                continue
            bits.append(f"{k}={v}")
    return f"seq={seq:<5} {kind:<34} {'  '.join(bits)}"


async def _drive_maybe_tailing(coro: Any, record_root: Path, tail_live: bool, verbose: bool) -> Any:
    if not tail_live:
        return await coro

    run_task = asyncio.ensure_future(coro)
    live = attach(record_root, poll_ms=20)

    def _drain() -> None:
        for env in live.read_new():
            if not verbose and is_reserved(str(env.get("kind", ""))):
                continue
            _err.print(_format_event_line(env))

    async def _stream() -> None:
        while True:
            _drain()
            await asyncio.sleep(0.02)

    stream_task = asyncio.ensure_future(_stream())
    try:
        result = await run_task
    finally:
        stream_task.cancel()
        try:
            await stream_task
        except asyncio.CancelledError:
            pass
        _drain()
    return result
