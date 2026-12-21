# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests which instances a confirmatory run takes, what it tells of pulls, and a failed case."""

from __future__ import annotations

import json
import subprocess
import sys
import time
from importlib import import_module
from types import SimpleNamespace

import pytest


@pytest.fixture
def confirmatory(monkeypatch):
    monkeypatch.setitem(sys.modules, "datasets", SimpleNamespace(load_dataset=None))
    return import_module("research.scripts.assay_swebench_confirmatory")


def _instances(*names):
    return [{"instance_id": name} for name in names]


@pytest.mark.parametrize(
    ("asked", "taken"),
    [("", ["a__1", "b__2"]), (" ", ["a__1", "b__2"]), ("b__2, ", ["b__2"]), (",", [])],
)
def test_the_instances_asked_for_are_taken_and_no_others(confirmatory, monkeypatch, asked, taken):
    dataset = [{"instance_id": "a__1", "repo": "a"}, {"instance_id": "b__2", "repo": "b"}]
    monkeypatch.setattr(confirmatory, "load_dataset", lambda _name, split: dataset)
    settings = confirmatory.Settings.from_environment({"SWEBENCH_INSTANCE_IDS": asked})

    instances = confirmatory.select_instances(settings)

    assert [instance["instance_id"] for instance in instances] == taken


async def test_each_image_is_requested_at_once_and_its_time_holds_the_wait(
    confirmatory, monkeypatch, capsys
):
    def pull_slowly(command, **_options):
        time.sleep(0.1)
        return subprocess.CompletedProcess(command, 0, stdout="", stderr="")

    monkeypatch.setattr(subprocess, "run", pull_slowly)

    await confirmatory.prepull_images(_instances("a__1", "b__2", "c__3"), concurrency=1)

    events = [json.loads(line) for line in capsys.readouterr().err.splitlines()]
    assert [event["kind"] for event in events] == ["ImageRequested"] * 3 + ["ImagePulled"] * 3
    assert events[-1]["payload"]["wall_ms"] >= 300


async def test_a_pull_that_fails_is_told_and_the_others_go_on(confirmatory, monkeypatch, capsys):
    def refuse_one(command, **_options):
        if "a_1776_1" in command[-1]:
            raise ValueError("odd output")
        return subprocess.CompletedProcess(command, 1, stdout="", stderr="no such image")

    monkeypatch.setattr(subprocess, "run", refuse_one)

    await confirmatory.prepull_images(_instances("a__1", "b__2"), concurrency=2)

    told = capsys.readouterr()
    assert "  pull error: ValueError('odd output')\n" in told.out
    missing = json.loads(told.err.splitlines()[-1])
    assert missing["kind"] == "ImageMissing"
    assert missing["payload"]["returncode"] == 1
    assert missing["payload"]["stderr_tail"] == "no such image"


async def test_a_case_that_cannot_be_prepared_ends_the_run_with_its_own_error(confirmatory):
    settings = confirmatory.Settings.from_environment({})

    with pytest.raises(KeyError, match="repo"):
        await confirmatory.prepare_cases(_instances("a__1", "b__2"), settings)
