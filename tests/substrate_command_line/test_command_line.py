# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the substrate command line end to end over real run records through Click's CliRunner."""

from click.testing import CliRunner
from msgspec import Struct

from substrate.runtime.execution import Runtime
from substrate.termination.recipes import threshold_count
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate_command_line import main
from substrate_command_line.utils import (
    EXIT_CONFIG,
    EXIT_FAILED,
    EXIT_OK,
    EXIT_PAUSED,
)

_PAUSE_RESUME_MODULE = """
from msgspec import Struct
from substrate.trigger import PerEvent
from substrate.termination import any_of, pause_await_input
from substrate.termination.policy import quiescence
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.trigger import Trigger


class S1(Struct, frozen=True):
    pass


class S2(Struct, frozen=True):
    pass


class Approve(Struct, frozen=True):
    ok: bool


async def s1(_i):
    yield S1()


async def s2(_i):
    yield S2()


def _pause_when(ctx):
    return ctx.counts("S1") >= 1 and ctx.counts("Approve") == 0


_s1 = Producer(s1, (S1,))
_s2 = Producer(s2, (S2,))

topo = Topology(
    producers=(_s1, _s2),
    initial=(Initial(_s1, input=None),),
    triggers=(
        Trigger(
            on=Approve,
            when=lambda ctx: bool(ctx.event.ok),
            start=_s2,
            input=lambda ctx: None,
            policy=PerEvent(),
        ),
    ),
    termination=any_of(
        pause_await_input(_pause_when, resume_condition="Approve"),
        quiescence(),
    ),
    external=(Approve,),
)


def approve():
    return Approve(ok=True)
"""


def test_cli_resume_continues_paused_run(tmp_path):
    mod = tmp_path / "pr.py"
    mod.write_text(_PAUSE_RESUME_MODULE)
    root = tmp_path / "run"
    runner = CliRunner()

    paused = runner.invoke(
        main, ["run", "--topology-module", f"{mod}:topo", "--root", str(root), "--persistent"]
    )
    assert paused.exit_code == EXIT_PAUSED, paused.output

    resumed = runner.invoke(
        main,
        [
            "resume",
            str(root),
            "--topology-module",
            f"{mod}:topo",
            "--input",
            f"{mod}:approve",
        ],
    )
    assert resumed.exit_code == EXIT_OK, resumed.output
    assert str(root) in resumed.stdout

    from substrate.record.record_reader import read_record

    kinds = [e["kind"] for e in read_record(root)]
    assert "Approve" in kinds and "S2" in kinds and "substrate.RunFinalised" in kinds
    seqs = [e["seq"] for e in read_record(root)]
    assert seqs == list(range(len(seqs)))


def test_cli_resume_requires_input(tmp_path):
    mod = tmp_path / "pr.py"
    mod.write_text(_PAUSE_RESUME_MODULE)
    root = tmp_path / "run"
    runner = CliRunner()
    runner.invoke(
        main, ["run", "--topology-module", f"{mod}:topo", "--root", str(root), "--persistent"]
    )
    res = runner.invoke(main, ["resume", str(root), "--topology-module", f"{mod}:topo"])
    assert res.exit_code != EXIT_OK


class CountReached(Struct, frozen=True):
    n: int


async def counter(_input):
    for n in range(1, 4):
        yield CountReached(n=n)


_counter = Producer(counter, (CountReached,))

_topo = Topology(
    producers=(_counter,),
    initial=(Initial(_counter, input=None),),
    termination=threshold_count("substrate.ProducerCompleted", 1),
)


def _run_record(tmp_path):
    import asyncio

    root = tmp_path / "run"
    asyncio.run(Runtime(root).run(_topo))
    return root


def test_run_topology_module_prints_root_and_exits_zero(tmp_path):
    runner = CliRunner()
    root = tmp_path / "out"
    res = runner.invoke(
        main, ["run", "--topology-module", f"{__file__}:_topo", "--root", str(root)]
    )
    assert res.exit_code == EXIT_OK
    assert str(root) in res.stdout


def test_run_missing_topology_is_config_error(tmp_path):
    runner = CliRunner()
    res = runner.invoke(main, ["run", "--root", str(tmp_path / "x")])
    assert res.exit_code == EXIT_CONFIG


def test_run_prints_root_on_config_error_when_root_known(tmp_path):
    runner = CliRunner()
    root = tmp_path / "out"
    res = runner.invoke(
        main, ["run", "--topology-module", str(tmp_path / "nope.py") + ":x", "--root", str(root)]
    )
    assert res.exit_code == EXIT_CONFIG
    assert str(root) in res.stdout


def test_run_topology_module_import_failure_is_clean_config_error(tmp_path):
    bad = tmp_path / "bad.py"
    bad.write_text("this_name_is_not_defined\n")
    runner = CliRunner()
    root = tmp_path / "out"
    res = runner.invoke(main, ["run", "--topology-module", f"{bad}:topo", "--root", str(root)])
    assert res.exit_code == EXIT_CONFIG
    assert "failed to import" in res.stderr
    assert "NameError" in res.stderr
    assert "Traceback" not in res.stderr


def test_run_topology_module_with_future_annotations_and_dataclass(tmp_path):
    mod = tmp_path / "user_topo.py"
    mod.write_text(
        "from __future__ import annotations\n"
        "from dataclasses import dataclass\n"
        "from msgspec import Struct\n"
        "from substrate.termination import threshold_count\n"
        "from substrate.producer.definition import Producer\nfrom substrate.topology.definition import Initial, Topology\n"
        "class Ping(Struct, frozen=True):\n    n: int\n"
        "@dataclass\nclass Config:\n    reps: int = 3\n"
        "async def pinger(_i):\n    yield Ping(n=1)\n"
        "_pinger = Producer(pinger, (Ping,))\n"
        "topo = Topology(\n"
        "    producers=(_pinger,),\n"
        "    initial=(Initial(_pinger, input=None),),\n"
        "    termination=threshold_count('substrate.ProducerCompleted', 1),\n"
        ")\n"
    )
    root = tmp_path / "out"
    res = CliRunner().invoke(main, ["run", "--topology-module", f"{mod}:topo", "--root", str(root)])
    assert res.exit_code == EXIT_OK, res.stderr
    assert root.exists()


def test_run_tail_streams_events(tmp_path):
    runner = CliRunner()
    root = tmp_path / "out"
    res = runner.invoke(
        main, ["run", "--topology-module", f"{__file__}:_topo", "--root", str(root), "--tail"]
    )
    assert res.exit_code == EXIT_OK
    assert str(root) in res.stdout
    assert "CountReached" in res.stderr


def test_run_tail_verbose_includes_lifecycle(tmp_path):
    runner = CliRunner()
    root = tmp_path / "out"
    res = runner.invoke(
        main,
        [
            "run",
            "--topology-module",
            f"{__file__}:_topo",
            "--root",
            str(root),
            "--tail",
            "--verbose",
        ],
    )
    assert res.exit_code == EXIT_OK
    assert "substrate.RunFinalised" in res.stderr


def test_tail_aligned_and_jsonl(tmp_path):
    root = _run_record(tmp_path)
    runner = CliRunner()
    aligned = runner.invoke(main, ["tail", str(root)])
    assert aligned.exit_code == 0
    assert "seq=0" in aligned.stdout and "substrate.RunStarted" in aligned.stdout
    assert "CountReached" in aligned.stdout
    jsonl = runner.invoke(main, ["tail", str(root), "--format", "jsonl"])
    assert '"kind":"substrate.RunStarted"' in jsonl.stdout.replace(" ", "")


def test_tail_filters_compose(tmp_path):
    root = _run_record(tmp_path)
    runner = CliRunner()
    res = runner.invoke(main, ["tail", str(root), "--kind", "CountReached"])
    assert res.exit_code == 0
    lines = [ln for ln in res.stdout.splitlines() if ln.strip()]
    assert lines and all("CountReached" in ln for ln in lines)


def test_inspect_why_cites_seq(tmp_path):
    root = _run_record(tmp_path)
    from substrate.record.record_reader import read_record

    started = next(e for e in read_record(root) if e["kind"] == "substrate.ProducerStarted")
    inst = started["payload"]["producer"]["instance"]
    runner = CliRunner()
    res = runner.invoke(main, ["inspect", str(root), "--producer", f"counter[{inst}]", "--why"])
    assert res.exit_code == 0
    assert "caused_by:" in res.stdout
    assert "RunStarted" in res.stdout


def test_replay_level2_ok(tmp_path):
    root = _run_record(tmp_path)
    runner = CliRunner()
    res = runner.invoke(main, ["replay", str(root), "--level", "2"])
    assert res.exit_code == 0
    assert "[OK] Level 2 replay successful." in res.stdout


def test_replay_level3b_is_deferred_not_silent(tmp_path):
    root = _run_record(tmp_path)
    runner = CliRunner()
    res = runner.invoke(main, ["replay", str(root), "--level", "3b"])
    assert res.exit_code != 0
    assert "deferred" in (res.stdout + res.stderr).lower()


def test_validate_module(tmp_path):
    mod = tmp_path / "topo.py"
    mod.write_text(
        "from msgspec import Struct\n"
        "from substrate.termination import threshold_count\n"
        "from substrate.producer.definition import Producer\nfrom substrate.topology.definition import Initial, Topology\n"
        "class E(Struct, frozen=True):\n    n: int\n"
        "async def p(_):\n    yield E(n=1)\n"
        "_p = Producer(p, (E,))\n"
        "topo = Topology(\n"
        "    producers=(_p,),\n"
        "    initial=(Initial(_p, input=None),),\n"
        "    termination=threshold_count('substrate.ProducerCompleted', 1),\n"
        ")\n"
    )
    runner = CliRunner()
    res = runner.invoke(main, ["validate", "--topology-module", f"{mod}:topo"])
    assert res.exit_code == 0
    assert "[OK] Topology validates." in res.stdout


def test_conformance_runs_the_suite_and_surfaces_deferred_distinctly(tmp_path):
    runner = CliRunner()
    res = runner.invoke(main, ["conformance", "--no-perf"])
    assert res.exit_code == EXIT_OK
    out = res.stdout + res.stderr
    assert "DEFERRED (spec-amended A1.1)" in out
    assert "[06/17] Replay round-trip" in out
    assert "SKIPPED" in out
    assert "[15/17] Performance floor" in out
    assert "deferred" in out.lower() and "skipped" in out.lower()


def test_conformance_with_perf_fails_honestly_if_floor_unmet(tmp_path):
    runner = CliRunner()
    res = runner.invoke(main, ["conformance"])
    out = res.stdout + res.stderr
    assert "appends/sec" in out
    assert res.exit_code in (EXIT_OK, EXIT_FAILED)


def test_stats_reads_writer_stats_sidecar(tmp_path):
    import asyncio

    root = tmp_path / "run"
    asyncio.run(Runtime(root, writer_stats=True).run(_topo))
    runner = CliRunner()
    res = runner.invoke(main, ["stats", str(root), "--sidecar", "writer_stats"])
    assert res.exit_code == 0
    assert "writer_stats:" in res.stdout


_VALIDATE_MODULE = """
from msgspec import Struct
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.trigger import Trigger, Once
from substrate.termination import all_completed
class Note(Struct, frozen=True):
    text: str
class FailEvent(Struct, frozen=True):
    pass
async def w(inp):
    yield Note(text="x")
_w = Producer(w, (Note,))
def _common(kind, external=()):
    return Topology(
        producers=(_w,),
        initial=(Initial(_w, input=None),),
        triggers=(Trigger(on=kind, start=_w, input=lambda ctx: None, policy=Once()),),
        termination=all_completed(),
        external=external,
    )
good = _common(Note)
external_trigger = _common(FailEvent, external=(FailEvent,))  # no Producer emits FailEvent; the topology declares it external
without_policy = Topology(producers=(_w,), initial=(Initial(_w, input=None),))
"""
_UNDECLARED_KIND_MODULE = f"{_VALIDATE_MODULE}undeclared = _common(FailEvent)\n"


def test_cli_validate_clean_topology_reports_counts(tmp_path):
    mod = tmp_path / "vt.py"
    mod.write_text(_VALIDATE_MODULE)
    res = CliRunner().invoke(main, ["validate", "--topology-module", f"{mod}:good"])
    assert res.exit_code == EXIT_OK, res.output
    assert "Producer kinds" in res.stdout and "[OK]" in res.stdout


def test_cli_validate_admits_trigger_on_external_kind(tmp_path):
    mod = tmp_path / "vt.py"
    mod.write_text(_VALIDATE_MODULE)
    res = CliRunner().invoke(main, ["validate", "--topology-module", f"{mod}:external_trigger"])
    assert res.exit_code == EXIT_OK, res.output
    assert "[OK]" in res.stdout


def test_cli_validate_flags_undeclared_kind(tmp_path):
    mod = tmp_path / "vt.py"
    mod.write_text(_UNDECLARED_KIND_MODULE)
    res = CliRunner().invoke(main, ["validate", "--topology-module", f"{mod}:undeclared"])
    assert res.exit_code == EXIT_CONFIG, res.output
    assert "[FAIL]" in res.output and "no producer emits FailEvent" in res.output


def test_cli_validate_notes_a_missing_termination_policy(tmp_path):
    mod = tmp_path / "vt.py"
    mod.write_text(_VALIDATE_MODULE)
    result = CliRunner().invoke(main, ["validate", "--topology-module", f"{mod}:without_policy"])
    assert result.exit_code == EXIT_OK, result.output
    assert "0 TerminationPolicy." in result.stdout
    assert "the run defaults to quiescence" in result.stdout


PROGRAM_VERBS = ("builder", "bundle", "chat", "daemon", "handoff", "language", "session")


def _listed_commands(output):
    return [line.split()[0] for line in output.split("Commands:")[1].splitlines() if line.strip()]


def test_help_lists_no_program_verb():
    result = CliRunner().invoke(main, ["--help"])
    assert result.exit_code == EXIT_OK, result.output
    listed = _listed_commands(result.output)
    assert "run" in listed and "replay" in listed
    assert not set(listed) & set(PROGRAM_VERBS)


def test_no_verb_prints_the_help_and_starts_no_chat():
    result = CliRunner().invoke(main, [])
    assert result.exit_code == EXIT_OK, result.output
    assert result.output == CliRunner().invoke(main, ["--help"]).output


def test_a_program_verb_is_not_a_command():
    result = CliRunner().invoke(main, ["chat"])
    assert result.exit_code != EXIT_OK
    assert "No such command" in result.output


def test_the_verbs_are_the_ten_the_package_keeps():
    assert sorted(main.commands) == [
        "conformance",
        "inspect",
        "install",
        "narrate",
        "replay",
        "resume",
        "run",
        "stats",
        "tail",
        "validate",
    ]


def test_the_topology_name_option_is_gone(tmp_path):
    result = CliRunner().invoke(
        main, ["run", "--topology", "debate", "--root", str(tmp_path / "x")]
    )
    assert result.exit_code == 2
    assert "No such option" in result.output
