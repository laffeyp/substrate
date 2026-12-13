# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Helpers shared by the command modules: exit codes, the stderr console, topology loading,
event-line formatting, the tailing drivers, and the config.toml loader."""

from __future__ import annotations

import asyncio
import importlib.util
import sys
import uuid
from pathlib import Path
from typing import Any, Callable

import click
from rich.console import Console

from substrate.kernel.kinds import FAILURE_KINDS
from substrate.kernel.log.live import attach
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.registration import get_topology
from substrate import topologies as bundled

EXIT_OK = 0
EXIT_FAILED = 1
EXIT_PAUSED = 2
EXIT_CONFIG = 64
EXIT_LOCKED = 65
EXIT_SIGINT = 130

_err = Console(stderr=True, markup=False)


def _load_topology(spec: str) -> Any:
    if ":" in spec and spec.split(":", 1)[0].endswith(".py"):
        return _load_attr(spec)
    try:
        bundled.register_all()
    except Exception:  # noqa: BLE001, S110 - bundled topologies are optional; never block a real run
        pass
    try:
        return get_topology(spec)
    except KeyError as exc:
        raise click.ClickException(str(exc)) from exc


def _load_attr(spec: str) -> Callable[..., Any]:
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
    return getattr(module, attr_name)  # type: ignore[no-any-return]


_FAILURE_KINDS = FAILURE_KINDS


def _failure_summary(root: Path) -> tuple[dict[str, int], int]:
    counts: dict[str, int] = {}
    for env in read_record(root):
        kind = str(env.get("kind", ""))
        if kind in _FAILURE_KINDS:
            short = kind.removeprefix("substrate.")
            counts[short] = counts.get(short, 0) + 1
    return counts, sum(counts.values())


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


async def _run_maybe_tailing(
    rt: Any, topology: Any, record_root: Path, tail_live: bool, verbose: bool
) -> Any:
    return await _drive_maybe_tailing(rt.run(topology), record_root, tail_live, verbose)


async def _resume_maybe_tailing(
    rt: Any, topology: Any, resume_event: Any, record_root: Path, tail_live: bool, verbose: bool
) -> Any:
    return await _drive_maybe_tailing(
        rt.resume(topology, resume_event=resume_event), record_root, tail_live, verbose
    )


async def _drive_maybe_tailing(coro: Any, record_root: Path, tail_live: bool, verbose: bool) -> Any:
    if not tail_live:
        return await coro

    run_task = asyncio.ensure_future(coro)
    live = attach(record_root, poll_ms=20)

    def _drain() -> None:
        for env in live.read_new():
            if not verbose and str(env.get("kind", "")).startswith("substrate."):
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


def _resolve_version() -> str:
    from importlib.metadata import PackageNotFoundError
    from importlib.metadata import version as _dist_version

    try:
        return _dist_version("substrate-kernel")
    except PackageNotFoundError:  # pragma: no cover — bare source tree, no installed metadata
        return "0.0.0"


def _config_path_default() -> Path:
    from substrate.home import substrate_home

    return substrate_home() / "config.toml"


def _load_config(path: Path | None = None) -> dict[str, Any]:
    import tomllib

    p = path if path is not None else _config_path_default()
    if not p.exists():
        return {}
    try:
        with p.open("rb") as fp:
            return tomllib.load(fp)
    except tomllib.TOMLDecodeError as exc:
        _err.print(f"[config] {p}: {type(exc).__name__}: {exc}; using defaults")
        return {}


def _defaults() -> dict[str, Any]:
    section = _load_config().get("defaults", {})
    if not isinstance(section, dict):
        section = {}
    return {
        "driver": str(section.get("driver", "deterministic")),
        "role": str(section.get("role", "default")),
        "bundle": section.get("bundle") or None,
        "workspace": str(section.get("workspace", ".")),
        "isolate": bool(section.get("isolate", False)),
    }
