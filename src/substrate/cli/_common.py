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

from substrate.kernel.constants import FAILURE_KINDS
from substrate.kernel.log.live import attach
from substrate.kernel.log.record import read_record
from substrate.kernel.topology import get_topology
from substrate import topologies as bundled

EXIT_OK = 0  # run finalised normally
EXIT_FAILED = 1  # run failed (view raised, writer crashed)
EXIT_PAUSED = 2  # run paused awaiting input (pause-await-input)
EXIT_CONFIG = 64  # configuration error (CLI args, topology import, registration)
EXIT_LOCKED = 65  # persistent-bus lock contention
EXIT_SIGINT = 130  # user interrupted

# Narration only; data goes to stdout via click.echo (unwrapped). markup=False is load-bearing:
# the narration lines start with literal tags like [config]/[lock]/[deferred]/[FAIL], which rich
# would otherwise parse as console-markup style tags and SILENTLY EAT (e.g. "[config] ..." would
# print as " ..."). This channel never uses markup, so disable it.
_err = Console(stderr=True, markup=False)


# ── topology loading (a CLI concern; uses only public Runtime/Topology) ──
def _load_topology(spec: str) -> Any:
    """Resolve a topology factory. `spec` is either a bundled-registry name or a
    `path/to/module.py:func` reference. The module path is executed with the user's
    privileges — no sandbox (technical §17); this is documented, not silent."""
    if ":" in spec and spec.split(":", 1)[0].endswith(".py"):
        return _load_attr(spec)
    # bundled registry name. Populate the bundled registry on demand via a DYNAMIC import, so the
    # CLI's STATIC import surface stays substrate.api-only (F-API-6; import-linter checks static
    # imports, not a runtime importlib call). If the bundled package is unavailable, fall through
    # to whatever is already registered.
    try:
        bundled.register_all()
    except Exception:  # noqa: BLE001, S110 - bundled topologies are optional; never block a real run
        pass
    try:
        return get_topology(spec)
    except KeyError as exc:
        raise click.ClickException(str(exc)) from exc


def _load_attr(spec: str) -> Callable[..., Any]:
    """Resolve a `path/to/module.py:attr` reference to the named attribute (a callable).
    The module path is executed with the user's privileges — no sandbox (technical §17);
    documented, not silent. Shared by topology loading and resume-event loading."""
    path_str, attr_name = spec.split(":", 1)
    path = Path(path_str)
    if not path.exists():
        raise click.ClickException(f"module not found: {path}")
    mod_spec = importlib.util.spec_from_file_location(f"_substrate_mod_{uuid.uuid4().hex}", path)
    if mod_spec is None or mod_spec.loader is None:
        raise click.ClickException(f"cannot load module: {path}")
    module = importlib.util.module_from_spec(mod_spec)
    # Register in sys.modules BEFORE exec (the standard importlib pattern). Without this, a user module
    # combining `from __future__ import annotations` with a `@dataclass` dies at import: dataclass reads
    # the module's globals via `sys.modules[cls.__module__].__dict__`, which is None when the module was
    # loaded from a file spec and never registered. Cleaned up on failure so a bad module
    # doesn't leak a half-initialised entry.
    sys.modules[mod_spec.name] = module
    try:
        mod_spec.loader.exec_module(module)
    except Exception as exc:
        # Importing/executing the user module failed (ImportError, SyntaxError, a raise at module
        # scope, ...). Surface it as a clean config error (-> EXIT_CONFIG) naming the cause, not a
        # raw traceback escaping the CLI.
        sys.modules.pop(mod_spec.name, None)  # don't leak a half-initialised module
        raise click.ClickException(f"failed to import {path}: {type(exc).__name__}: {exc}") from exc
    if not hasattr(module, attr_name):
        raise click.ClickException(f"module {path} has no attribute {attr_name!r}")
    return getattr(module, attr_name)  # type: ignore[no-any-return]


_FAILURE_KINDS = FAILURE_KINDS


def _failure_summary(root: Path) -> tuple[dict[str, int], int]:
    """Count the authoring-failure events on a record, so a run that finalised but silently did
    nothing is surfaced to the AUTHOR (not merely honest on the record). Returns (counts, total)."""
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
    """One aligned human-readable line for `tail` (design §5.2 default format)."""
    seq = env.get("seq")
    kind = str(env.get("kind", ""))
    payload = env.get("payload") or {}
    ref = env.get("producer")
    bits: list[str] = []
    if ref:
        bits.append(f"producer={_producer_label(ref)}")
    if isinstance(payload, dict):
        for k, v in payload.items():
            if k in ("topology", "schemas", "baseline"):  # large; elide in the aligned view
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
    """Drive a run/resume coroutine; when `tail_live`, concurrently stream its events to
    stderr over a read-only follower as it progresses (design §5.1 `--tail`/`--verbose`).
    The follower is the same F-PERS-4 read-only attach path — it observes the record, never
    the runtime's internals. The follower task is cancelled once the drive task completes
    (and one final drain catches the tail)."""
    if not tail_live:
        return await coro

    run_task = asyncio.ensure_future(coro)
    live = attach(record_root, poll_ms=20)  # one follower, cursor shared across drains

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
        _drain()  # final drain: emit anything written between the last poll and run end
    return result


def _resolve_version() -> str:
    # resolved locally (not imported from the package top level) to keep the F-API-6 boundary — cli
    # imports only substrate.api. click's default --version lookup infers the dist from the import name
    # ("substrate"), but the dist is "substrate-kernel", so the default raised a traceback.
    from importlib.metadata import PackageNotFoundError
    from importlib.metadata import version as _dist_version

    try:
        return _dist_version("substrate-kernel")
    except PackageNotFoundError:  # pragma: no cover — bare source tree, no installed metadata
        return "0.0.0"


# ── piece D: chat + daemon verbs; config loader ────────────────────


def _config_path_default() -> Path:
    from substrate.kernel.constants import substrate_home

    return substrate_home() / "config.toml"


def _load_config(path: Path | None = None) -> dict[str, Any]:
    """Read `~/.substrate/config.toml`. Missing file → empty dict; malformed
    TOML → empty dict with a stderr warning. The CLI applies section-specific
    defaults on top of whatever this returns."""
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
    """`[defaults]` block from the config, with baked-in fallbacks matching
    session/templates/config.toml."""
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
