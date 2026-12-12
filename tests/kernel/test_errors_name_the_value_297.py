# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Kernel sprint 297: an error names the value it failed on (design spec §6.2).

`repr()` of an `OSError` keeps errno and the OS text and drops the path, so a session's record read
`FileNotFoundError(2, 'No such file or directory')` for a working folder no one could see. Each test
reads the text a reader of the record, or of a raised error, actually gets.
"""

from __future__ import annotations

import sys
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from msgspec import Struct

from substrate.kernel.kinds import PRODUCER_FAILED
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.kernel.termination import quiescence
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer
from substrate.agents.command_line.responder import CliResponder
from substrate.agents.model_call import ModelRequest
from substrate.kernel.errors import describe_error
from substrate.record_views.divergence import error_sentinel


class Tick(Struct, frozen=True):
    n: int


def _real_oserror(path: Path) -> OSError:
    try:
        path.open()
    except OSError as exc:
        return exc
    raise AssertionError("the path exists")


def test_an_oserror_names_its_path(tmp_path: Path) -> None:
    missing = tmp_path / "no-such-folder" / "file.txt"
    text = describe_error(_real_oserror(missing))
    assert text.startswith("FileNotFoundError: ")
    assert str(missing) in text


def test_a_chained_error_names_its_cause(tmp_path: Path) -> None:
    missing = tmp_path / "gone"
    try:
        try:
            missing.open()
        except OSError as inner:
            raise RuntimeError("could not load the role file") from inner
    except RuntimeError as outer:
        text = describe_error(outer)
    assert text.startswith(
        "RuntimeError: could not load the role file; caused by FileNotFoundError: "
    )
    assert str(missing) in text


def test_an_empty_message_names_the_class() -> None:
    assert describe_error(TimeoutError()) == "TimeoutError"


async def test_producer_failed_names_the_path(tmp_path: Path) -> None:
    missing = tmp_path / "missing-input.txt"

    async def _reads(_inp: object) -> AsyncIterator[Tick]:
        missing.read_text()
        yield Tick(n=1)

    reader = Producer(_reads, (Tick,))
    topo = Topology(
        producers=(reader,), initial=(Initial(reader, input=None),), termination=quiescence()
    )

    await Runtime(tmp_path / "rec").run(topo)
    failed = [e["payload"] for e in read_record(tmp_path / "rec") if e["kind"] == PRODUCER_FAILED]
    assert len(failed) == 1
    assert str(missing) in failed[0]["error"], failed[0]["error"]


async def test_cli_names_a_missing_working_folder(tmp_path: Path) -> None:
    gone = tmp_path / "workspace-that-was-deleted"
    responder = CliResponder(
        [sys.executable, "-c", "print('hi')"], name="claude:opus-4-5", cwd=gone
    )
    with pytest.raises(FileNotFoundError) as caught:
        await responder.respond(ModelRequest(prompt="hello"))
    text = describe_error(caught.value)
    assert "claude:opus-4-5" in text and str(gone) in text and "working folder" in text, text


async def test_cli_names_a_missing_program(tmp_path: Path) -> None:
    responder = CliResponder(["no-such-cli-297"], name="ghost", cwd=tmp_path)
    with pytest.raises(FileNotFoundError) as caught:
        await responder.respond(ModelRequest(prompt="hello"))
    text = describe_error(caught.value)
    assert "ghost" in text and "no-such-cli-297" in text and "PATH" in text, text


def test_the_inspector_still_keeps_the_class() -> None:
    assert (
        error_sentinel("FileNotFoundError: [Errno 2] No such file or directory: '/x'")
        == "<FileNotFoundError>"
    )
    assert (
        error_sentinel("FileNotFoundError(2, 'No such file or directory')") == "<FileNotFoundError>"
    )


def test_no_record_site_writes_a_repr() -> None:
    """The sites the research note lists turn exceptions into text through describe_error."""
    root = Path(__file__).resolve().parents[2] / "src" / "substrate"
    files = [
        "kernel/runtime.py",
        "kernel/bus.py",
        "kernel/topology.py",
        "session/session_prompt_producer.py",
        "session/skills.py",
        "agents/patterns/coding_flow/__init__.py",
    ]
    offenders = []
    for rel in files:
        for no, line in enumerate((root / rel).read_text().splitlines(), 1):
            if "repr(exc)" in line or "{exc!r}" in line:
                offenders.append(f"{rel}:{no}")
    assert not offenders, offenders
