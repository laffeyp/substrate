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

from substrate.record.record_reader import read_record
from substrate.producer.definition import Producer
from substrate.topology.definition import Initial, Topology
from substrate.termination.policy import quiescence
from substrate.cli import main
from substrate.cli._common import EXIT_FAILED, EXIT_OK
from substrate.testing_support.assertions import normalize
from substrate.testing_support.assertions import pin_frames

_FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "characterization"


class _Done(Struct, frozen=True):
    n: int


async def _finisher(inp):
    yield _Done(n=1)


_finisher_producer = Producer(_finisher, (_Done,))
_good_topology = Topology(
    producers=(_finisher_producer,),
    initial=(Initial(_finisher_producer, input=None),),
    termination=quiescence(),
)
_GOOD = f"{__file__}:_good_topology"

_BROKEN = """
from substrate.termination.policy import quiescence
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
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
    assert res.exit_code == EXIT_OK
    assert "WARNING" in res.output and "ProducerFailed" in res.output


def test_run_strict_exits_nonzero_on_failure(tmp_path):
    mod = tmp_path / "broken.py"
    mod.write_text(_BROKEN)
    res = CliRunner().invoke(
        main,
        ["run", "--topology-module", f"{mod}:build", "--root", str(tmp_path / "r2"), "--strict"],
    )
    assert res.exit_code == EXIT_FAILED


def test_good_run_has_no_warning(tmp_path):
    res = CliRunner().invoke(
        main, ["run", "--topology-module", _GOOD, "--root", str(tmp_path / "cr")]
    )
    assert res.exit_code == EXIT_OK
    assert "WARNING" not in res.output


def test_narrate_summary_header_shows_failures_on_line_one(tmp_path):
    mod = tmp_path / "broken.py"
    mod.write_text(_BROKEN)
    root = tmp_path / "r3"
    CliRunner().invoke(main, ["run", "--topology-module", f"{mod}:build", "--root", str(root)])
    res = CliRunner().invoke(main, ["narrate", str(root), "--summary"])
    assert res.exit_code == EXIT_OK
    first = res.output.strip().splitlines()[0]
    assert "FAILURE" in first


def test_narrate_default_mode_footers_failures(tmp_path):
    mod = tmp_path / "broken.py"
    mod.write_text(_BROKEN)
    root = tmp_path / "r4"
    CliRunner().invoke(main, ["run", "--topology-module", f"{mod}:build", "--root", str(root)])
    res = CliRunner().invoke(main, ["narrate", str(root)])
    assert "FAILED" in res.output
    assert "authoring failure" in res.output


def test_narrate_summary_clean_run_does_not_cry_wolf(tmp_path):
    root = tmp_path / "cr"
    CliRunner().invoke(main, ["run", "--topology-module", _GOOD, "--root", str(root)])
    res = CliRunner().invoke(main, ["narrate", str(root), "--summary"])
    first = res.output.strip().splitlines()[0]
    assert "FAILURE" not in first and first.startswith("Run finalised")


def test_cli_failure_frame_stream_is_pinned(tmp_path):
    mod = tmp_path / "broken.py"
    mod.write_text(_BROKEN)
    root = tmp_path / "r_pin"
    CliRunner().invoke(main, ["run", "--topology-module", f"{mod}:build", "--root", str(root)])
    diffs = pin_frames(normalize(list(read_record(root))), _FIXTURE_DIR / "cli_failure.frames.json")
    assert diffs == [], f"CLI-failure frame stream diverged from the committed fixture: {diffs[:5]}"


def test_inspect_bad_producer_ref_is_clean_error(tmp_path):
    CliRunner().invoke(main, ["run", "--topology-module", _GOOD, "--root", str(tmp_path / "cr")])
    res = CliRunner().invoke(
        main, ["inspect", str(tmp_path / "cr"), "--producer", "judge", "--why"]
    )
    assert res.exit_code != EXIT_OK
    assert "[config]" in res.output
    assert "Traceback" not in res.output


def test_an_error_that_names_a_long_path_stays_on_one_line(tmp_path: Path) -> None:
    folder = tmp_path / ("long" * 20) / ("path" * 20)
    folder.mkdir(parents=True)
    module = folder / "module.py"
    module.write_text("present = 1\n")
    result = CliRunner().invoke(
        main,
        ["run", "--topology-module", f"{module}:absent", "--root", str(tmp_path / "record")],
    )
    assert result.exit_code == 64
    assert f"module {module} has no attribute 'absent'" in result.output
