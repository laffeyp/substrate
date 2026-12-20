# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Holds what the commands share: exit codes, stderr output, module loading and event lines."""

from __future__ import annotations

import asyncio
import importlib.util
import sys
import uuid
from collections.abc import Coroutine, Iterator
from contextlib import contextmanager
from functools import cache
from pathlib import Path
from types import ModuleType
from typing import Any

import click
import msgspec
from rich.console import Console

from substrate.bus.phase import RunStatus
from substrate.event import Event, ProducerRef
from substrate.event.kinds import (
    INPUT_BUILD_FAILED,
    PREDICATE_QUARANTINED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    is_reserved,
)
from substrate.exceptions import BusLockedError, RegistrationError, UnsupportedPlatformError
from substrate.record.live import LiveRecord, attach
from substrate.topology.run_result import RunResult
from substrate.topology.topology import Topology
from substrate.utils import describe_error

EXIT_OK = 0
EXIT_FAILED = 1
EXIT_PAUSED = 2
EXIT_CONFIG = 64
EXIT_LOCKED = 65
EXIT_SIGINT = 130
EXIT_CODES: dict[RunStatus, int] = {
    RunStatus.FINALISED: EXIT_OK,
    RunStatus.FAILED: EXIT_FAILED,
    RunStatus.PAUSED: EXIT_PAUSED,
}

_TAIL_POLL_S = 0.02

console = Console(stderr=True, markup=False, soft_wrap=True)
_err = console

topology_module_option = click.option(
    "--topology-module",
    help="path/to/module.py:attribute — EXECUTES that module as code with your privileges "
    "(no sandbox); only point it at code you trust",
)
tail_option = click.option(
    "--tail", is_flag=True, help="stream events to stderr while the run progresses"
)
verbose_option = click.option(
    "--verbose", is_flag=True, help="with --tail, also stream substrate.* lifecycle events"
)


@cache
def _load_module(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(f"_substrate_mod_{uuid.uuid4().hex}", path)
    if spec is None or spec.loader is None:
        raise click.ClickException(f"cannot load module: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    try:
        spec.loader.exec_module(module)
    except Exception as error:
        del sys.modules[spec.name]
        raise click.ClickException(f"failed to import {path}: {describe_error(error)}") from error
    return module


def load_attribute(reference: str) -> object:
    path_text, separator, name = reference.partition(":")
    if not separator:
        raise click.ClickException(f"expected path/to/module.py:attribute, got {reference!r}")
    path = Path(path_text)
    if not path.exists():
        raise click.ClickException(f"module not found: {path}")
    module = _load_module(path.resolve())
    if not hasattr(module, name):
        raise click.ClickException(f"module {path} has no attribute {name!r}")
    return getattr(module, name)


def load_topology(reference: str | None) -> Topology:
    if reference is None:
        raise click.ClickException("--topology-module is required")
    topology = load_attribute(reference)
    if not isinstance(topology, Topology):
        raise click.ClickException(
            f"{reference} is of type {type(topology).__name__}, not a Topology"
        )
    return topology


def _load_attr(spec: str) -> Any:
    return load_attribute(spec)


FAILURE_KINDS: frozenset[str] = frozenset(
    {PRODUCER_FAILED, INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, PRODUCER_EMITTED_INVALID}
)

_ELIDED_FIELDS = frozenset({"topology", "schemas", "baseline"})


def producer_label(producer: ProducerRef) -> str:
    return f"{producer.kind}[{producer.instance}]"


def format_event_line(event: Event) -> str:
    fields = [] if event.producer is None else [f"producer={producer_label(event.producer)}"]
    if isinstance(event.payload, dict):
        fields.extend(
            f"{name}={value}" for name, value in event.payload.items() if name not in _ELIDED_FIELDS
        )
    return f"seq={event.seq:<5} {event.kind:<34} {'  '.join(fields)}"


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


def _print_new_events(live: LiveRecord, *, lifecycle: bool) -> None:
    for frame in live.read_new():
        if lifecycle or not is_reserved(frame["kind"]):
            console.print(format_event_line(msgspec.convert(frame, Event)))


async def follow_run(
    run: Coroutine[Any, Any, RunResult], record_root: Path, *, lifecycle: bool
) -> RunResult:
    live = attach(record_root)
    running = asyncio.create_task(run)
    try:
        while not running.done():
            _print_new_events(live, lifecycle=lifecycle)
            await asyncio.wait({running}, timeout=_TAIL_POLL_S)
        return await running
    finally:
        running.cancel()
        await asyncio.wait({running})
        _print_new_events(live, lifecycle=lifecycle)


@contextmanager
def exit_on_failure(record_root: Path) -> Iterator[None]:
    try:
        yield
    except KeyboardInterrupt:
        code = EXIT_SIGINT
    except click.ClickException as error:
        console.print(f"[config] {error.message}")
        code = EXIT_CONFIG
    except BusLockedError as error:
        console.print(f"[lock] {error}")
        code = EXIT_LOCKED
    except (RegistrationError, UnsupportedPlatformError) as error:
        console.print(f"[config] {describe_error(error)}")
        code = EXIT_CONFIG
    else:
        return
    click.echo(str(record_root))
    sys.exit(code)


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
