# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Prints the events of a test's records as they are written, for a test with a live model."""

from __future__ import annotations

import os
import sys
import threading
import time
from collections.abc import Iterator
from pathlib import Path

import pytest

from substrate import LiveRecord, attach
from substrate.event.kinds import (
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    TRIGGER_FIRED,
)

POLL_S = 0.2


def gist_of(event: dict[str, object]) -> str:
    payload = event.get("payload")
    if not isinstance(payload, dict):
        return ""
    kind = event.get("kind")
    if kind == TRIGGER_FIRED:
        return f"{payload.get('trigger_id')} -> {payload.get('factory')}"
    if kind in (PRODUCER_STARTED, PRODUCER_COMPLETED):
        producer = payload.get("producer")
        return str(producer.get("kind")) if isinstance(producer, dict) else ""
    if kind == PRODUCER_FAILED:
        return str(payload.get("error", ""))[:200]
    told = [payload[name] for name in ("text", "error", "reason", "tool") if payload.get(name)]
    if not told and "output" in payload:
        told = [payload["output"]]
    return str(told[0]).replace("\n", " ")[:140] if told else ""


class LiveEvents:
    def __init__(self, folder: Path, test_name: str) -> None:
        self._folder = folder
        self._test_name = test_name
        self._started = time.monotonic()
        self._followers: dict[Path, LiveRecord] = {}
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._follow, daemon=True)

    def __enter__(self) -> LiveEvents:
        self._thread.start()
        return self

    def __exit__(self, *_: object) -> None:
        self._stop.set()
        self._thread.join(timeout=5)

    def _follow(self) -> None:
        while not self._stop.wait(POLL_S):
            self._print_new_events()
        self._print_new_events()

    def _print_new_events(self) -> None:
        for segment in self._folder.rglob("events-*.jsonl"):
            if segment.parent not in self._followers:
                self._followers[segment.parent] = attach(segment.parent)
        for root, follower in self._followers.items():
            for event in self._new_events(root, follower):
                self._print(
                    f"{time.monotonic() - self._started:6.1f}s {root.relative_to(self._folder)} "
                    f"#{event.get('seq')} {event.get('kind')} {gist_of(event)}"
                )

    def _new_events(self, root: Path, follower: LiveRecord) -> list[dict[str, object]]:
        try:
            return list(follower.read_new())
        except Exception as error:  # noqa: BLE001 — shown, then the next poll reads on
            self._print(f"{root.name}: read failed: {error!r}")
            return []

    def _print(self, text: str) -> None:
        print(f"[{self._test_name}] {text}", file=sys.__stderr__, flush=True)


@pytest.fixture(autouse=True)
def _live_events(request: pytest.FixtureRequest) -> Iterator[None]:
    is_live = request.node.get_closest_marker("realmodel") is not None
    if not is_live and not os.environ.get("SUBSTRATE_TEST_EVENTS"):
        yield
        return
    with LiveEvents(request.getfixturevalue("tmp_path"), request.node.name):
        yield
