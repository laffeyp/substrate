# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""CLI surfaces authoring failures + clean inspect errors (review #19 DX-1, CLI-1).

A run that finalises while Producers/inputs/predicates failed must LOOK broken to the author
(a WARNING line, and a nonzero exit under --strict); a bad inspect ref must be a clean [config]
error, not a raw traceback.
"""

from pathlib import Path

from click.testing import CliRunner
from msgspec import Struct

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.producer import Producer
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.registration import register_topology
from substrate.kernel.termination import quiescence
from substrate.cli import main
from substrate.cli._common import EXIT_FAILED, EXIT_OK
from substrate.testing import normalize
from substrate.testing import pin_frames

_FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "characterization"


class _Done(Struct, frozen=True):
    n: int


async def _finisher(inp):
    yield _Done(n=1)


_finisher_producer = Producer(_finisher, (_Done,))
register_topology(
    "cli_failure_surfacing_good",
    Topology(
        producers=(_finisher_producer,),
        initial=(Initial(_finisher_producer, input=None),),
        termination=quiescence(),
    ),
)
_GOOD = "cli_failure_surfacing_good"

_BROKEN = """
from substrate.kernel.termination import quiescence
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer
from msgspec import Struct


class Ping(Struct, frozen=True):
    n: int


async def pinger(inp):
    raise RuntimeError("boom")
    yield Ping(n=1)  # unreachable; makes this an async generator


# the committed cli_failure.frames.json pins the recorded fingerprint qualname
pinger.__qualname__ = "build.<locals>.<lambda>"
_pinger = Producer(pinger, (Ping,))
build = Topology(
    producers=(_pinger,),
    initial=(Initial(_pinger, input=None),),
    termination=quiescence(),
)
"""


def test_run_surfaces_failures(tmp_path):
    mod = tmp_path / "broken.py"
    mod.write_text(_BROKEN)
    res = CliRunner().invoke(
        main, ["run", "--topology-module", f"{mod}:build", "--root", str(tmp_path / "r1")]
    )
    # the run still finalises (quiescence), but the failure is now SURFACED, not silent
    assert res.exit_code == EXIT_OK
    assert "WARNING" in res.output and "ProducerFailed" in res.output


def test_run_strict_exits_nonzero_on_failure(tmp_path):
    mod = tmp_path / "broken.py"
    mod.write_text(_BROKEN)
    res = CliRunner().invoke(
        main,
        ["run", "--topology-module", f"{mod}:build", "--root", str(tmp_path / "r2"), "--strict"],
    )
    assert res.exit_code == EXIT_FAILED  # --strict turns the failure into a nonzero exit


def test_good_run_has_no_warning(tmp_path):
    res = CliRunner().invoke(main, ["run", "--topology", _GOOD, "--root", str(tmp_path / "cr")])
    assert res.exit_code == EXIT_OK
    assert "WARNING" not in res.output


def test_narrate_summary_header_shows_failures_on_line_one(tmp_path):
    # review #26 highest-leverage fix: a finalised-but-broken run must LOOK broken in the
    # summary HEADER (line 1), not bury the alarm on line 3 where a skimmer misses it.
    mod = tmp_path / "broken.py"
    mod.write_text(_BROKEN)
    root = tmp_path / "r3"
    CliRunner().invoke(main, ["run", "--topology-module", f"{mod}:build", "--root", str(root)])
    res = CliRunner().invoke(main, ["narrate", str(root), "--summary"])
    assert res.exit_code == EXIT_OK
    first = res.output.strip().splitlines()[0]
    assert "FAILURE" in first  # the alarm is on line 1, not buried


def test_narrate_default_mode_footers_failures(tmp_path):
    mod = tmp_path / "broken.py"
    mod.write_text(_BROKEN)
    root = tmp_path / "r4"
    CliRunner().invoke(main, ["run", "--topology-module", f"{mod}:build", "--root", str(root)])
    res = CliRunner().invoke(main, ["narrate", str(root)])
    assert "FAILED" in res.output  # the failure beat is in the stream...
    assert "authoring failure" in res.output  # ...and a footer points at the digest


def test_narrate_summary_clean_run_does_not_cry_wolf(tmp_path):
    root = tmp_path / "cr"
    CliRunner().invoke(main, ["run", "--topology", _GOOD, "--root", str(root)])
    res = CliRunner().invoke(main, ["narrate", str(root), "--summary"])
    first = res.output.strip().splitlines()[0]
    assert "FAILURE" not in first and first.startswith("Run finalised")


def test_cli_failure_frame_stream_is_pinned(tmp_path):
    """Frame-level pin (sprint 361): the kernel-failure path — a Producer that raises on first
    yield, surfaced through the CLI — writes a frame stream (ProducerStarted, ProducerFailed,
    TerminationMatched, RunFinalised) that matches the committed fixture via 359's comparator.
    The tests above assert the WARNING line and exit code but not the frame stream; this pins it.
    The comparator sentinels the error repr (`<RuntimeError>`), so the tmp path in the traceback
    is not per-run noise; no normalization is needed."""
    mod = tmp_path / "broken.py"
    mod.write_text(_BROKEN)
    root = tmp_path / "r_pin"
    CliRunner().invoke(main, ["run", "--topology-module", f"{mod}:build", "--root", str(root)])
    diffs = pin_frames(normalize(list(read_record(root))), _FIXTURE_DIR / "cli_failure.frames.json")
    assert diffs == [], f"CLI-failure frame stream diverged from the committed fixture: {diffs[:5]}"


def test_inspect_bad_producer_ref_is_clean_error(tmp_path):
    CliRunner().invoke(main, ["run", "--topology", _GOOD, "--root", str(tmp_path / "cr")])
    res = CliRunner().invoke(
        main, ["inspect", str(tmp_path / "cr"), "--producer", "judge", "--why"]
    )
    assert res.exit_code != EXIT_OK
    assert "[config]" in res.output
    assert "Traceback" not in res.output  # a clean error, not a Python stack trace
