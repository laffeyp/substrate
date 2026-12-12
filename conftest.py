# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Pytest session hygiene — clear stale bytecode before collection, give the run its own
SUBSTRATE_HOME, and print live events for real-model tests.

An editable install plus repeated cross-session runs can leave stale `.pyc` that SHADOWS edited
source (an old compiled function body runs while the source reads correct), producing PHANTOM
test failures — review #22 (Lens 5) found this nearly caused two false bug reports, including a
spurious "HIGH" one. Clearing `__pycache__` under the package before the session, and not writing
new bytecode for the run, keeps "green means green".
"""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Iterator

import pytest


def pytest_configure(config: object) -> None:
    """Clear the package's compiled bytecode and stop writing more for this session."""
    del config  # unused; pytest passes the Config object by name
    sys.dont_write_bytecode = True
    pkg = Path(__file__).parent / "src" / "substrate"
    for pycache in pkg.rglob("__pycache__"):
        shutil.rmtree(pycache, ignore_errors=True)


# Test-session state root (UI sprint 097; same fix as substrate-ui sprint 093). Every test run
# gets a fresh SUBSTRATE_HOME, set at conftest import so it is in place before any test module
# imports substrate. Without it, kernel tests that open sessions wrote into the user's real
# ~/.substrate/sessions: 2026-10-01, the real-model tier's no_escape_guard caught it, and 147
# session dirs had appeared there that day. The guard below still watches the REAL
# ~/.substrate, so from here on it fires only on a genuine escape.
_TEST_HOME = tempfile.mkdtemp(prefix="substrate-kernel-test-home-")
os.environ["SUBSTRATE_HOME"] = _TEST_HOME


@pytest.fixture(autouse=True, scope="session")
def _remove_test_substrate_home() -> Iterator[None]:
    yield
    shutil.rmtree(_TEST_HOME, ignore_errors=True)


# ── Live event log (2026-10-09) ────────────────────────────────────────────────────────────────
# A real-model test is one sample of a stochastic run; when it stalls, the record shows where.
# This prints every event of every record a test writes under its tmp_path, as it is written,
# one line each, to the terminal (sys.__stderr__, past pytest's capture). On for real-model
# tests; SUBSTRATE_TEST_EVENTS=1 turns it on for every test.

_EVENT_POLL_S = 0.2


def _event_gist(env: dict[str, object]) -> str:
    payload = env.get("payload")
    if not isinstance(payload, dict):
        return ""
    kind = str(env.get("kind", ""))
    if kind == "substrate.TriggerFired":
        return f"{payload.get('trigger_id')} -> {payload.get('factory')}"
    if kind in ("substrate.ProducerStarted", "substrate.ProducerCompleted"):
        producer = payload.get("producer")
        return str(producer.get("kind")) if isinstance(producer, dict) else ""
    if kind == "substrate.ProducerFailed":
        return str(payload.get("error", ""))[:200]
    for key in ("text", "error", "reason", "tool"):
        if payload.get(key):
            return str(payload[key]).replace("\n", " ")[:140]
    if "output" in payload:
        return str(payload["output"]).replace("\n", " ")[:140]
    return ""


def _follow_records(tmp_path: Path, name: str, stop: "threading.Event", started: float) -> None:
    from substrate.kernel.log.live import attach

    followers: dict[Path, object] = {}

    def drain() -> None:
        for events_file in tmp_path.rglob("events-*.jsonl"):
            root = events_file.parent
            if root not in followers:
                followers[root] = attach(root)
        for root, follower in followers.items():
            try:
                batch = follower.read_new()  # type: ignore[attr-defined]
            except Exception as exc:  # noqa: BLE001 — shown, then the next poll reads on
                sys.__stderr__.write(f"[{name}] {root.name}: read failed: {exc!r}\n")
                batch = []
            for env in batch:
                line = (
                    f"[{name}] {time.monotonic() - started:6.1f}s {root.relative_to(tmp_path)} "
                    f"#{env.get('seq')} {env.get('kind')} {_event_gist(env)}"
                )
                sys.__stderr__.write(line + "\n")
                sys.__stderr__.flush()

    while not stop.wait(_EVENT_POLL_S):
        drain()
    drain()


@pytest.fixture(autouse=True)
def _live_event_log(request: pytest.FixtureRequest) -> Iterator[None]:
    if not (
        request.node.get_closest_marker("realmodel") or os.environ.get("SUBSTRATE_TEST_EVENTS")
    ):
        yield
        return
    tmp_path: Path = request.getfixturevalue("tmp_path")
    stop = threading.Event()
    thread = threading.Thread(
        target=_follow_records,
        args=(tmp_path, request.node.name, stop, time.monotonic()),
        daemon=True,
    )
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join(timeout=5)
