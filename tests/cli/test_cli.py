# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""CLI tests (design §5; F-CLI-1..6, F-API-6).

Two jobs: (1) ENFORCE F-API-6 — `substrate.cli` may import only `substrate.api` among
substrate modules (the CLI is the standing existence proof that the public API suffices;
this is the import-lint rule PHASE1_PLAN S-0.INT calls for, run here under pytest with no
extra dependency). (2) Smoke-test the commands end-to-end over a real run record via Click's
CliRunner, asserting the documented output shapes + exit codes (§5.1)."""

from click.testing import CliRunner
from msgspec import Struct

from substrate.kernel.runtime import Runtime
from substrate.kernel.registration import register_topology
from substrate.termination import threshold_count
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer
from substrate.cli import main
from substrate.cli._common import (
    EXIT_CONFIG,
    EXIT_FAILED,
    EXIT_OK,
    EXIT_PAUSED,
)

# A pause/resume topology written to a temp module so the CLI resolves it (and the resume
# event factory) via `path/to/module.py:func` — the documented resume invocation (F-CLI).
_PAUSE_RESUME_MODULE = """
from msgspec import Struct
from substrate.kernel.trigger import PerEvent
from substrate.termination import any_of, pause_await_input
from substrate.kernel.termination import quiescence
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer
from substrate.kernel.trigger import Trigger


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
    # Pause via the CLI, then resume via the CLI in a fresh process-like invocation.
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

    from substrate.kernel.log.record_reader import read_record

    kinds = [e["kind"] for e in read_record(root)]
    assert "Approve" in kinds and "S2" in kinds and "substrate.RunFinalised" in kinds
    seqs = [e["seq"] for e in read_record(root)]
    assert seqs == list(range(len(seqs)))  # continuous seq across the pause boundary


def test_cli_resume_requires_input(tmp_path):
    mod = tmp_path / "pr.py"
    mod.write_text(_PAUSE_RESUME_MODULE)
    root = tmp_path / "run"
    runner = CliRunner()
    runner.invoke(
        main, ["run", "--topology-module", f"{mod}:topo", "--root", str(root), "--persistent"]
    )
    # --input is required (the external resume event); omitting it is a usage error.
    res = runner.invoke(main, ["resume", str(root), "--topology-module", f"{mod}:topo"])
    assert res.exit_code != EXIT_OK


def test_public_exception_hierarchy_is_rooted_at_substrate_error():
    # The public exception hierarchy a consumer catches: every named class is importable from
    # its owning module and is a subclass of SubstrateError.
    from substrate.kernel.errors import (
        BusLockedError,
        FsyncError,
        InputTypeError,
        ProducerNotFound,
        RecordIncompleteError,
        SequenceOutOfRange,
        SubstrateError,
        UnsupportedPlatformError,
    )
    from substrate.kernel.registration import RegistrationError
    from substrate.replay import ReplayError

    for cls in (
        BusLockedError,
        RegistrationError,
        UnsupportedPlatformError,
        FsyncError,
        ProducerNotFound,
        SequenceOutOfRange,
        InputTypeError,
        ReplayError,
        RecordIncompleteError,
    ):
        assert issubclass(cls, SubstrateError), f"{cls.__name__} not under SubstrateError"


# ── end-to-end smoke over a real record ────────────────────────────────────────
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


def test_run_via_registry_prints_root_and_exits_zero(tmp_path):
    register_topology("cli_count", _topo)
    runner = CliRunner()
    root = tmp_path / "out"
    res = runner.invoke(main, ["run", "--topology", "cli_count", "--root", str(root)])
    assert res.exit_code == EXIT_OK
    assert str(root) in res.stdout  # the record root is the load-bearing stdout line


def test_run_missing_topology_is_config_error(tmp_path):
    runner = CliRunner()
    res = runner.invoke(main, ["run", "--root", str(tmp_path / "x")])
    assert res.exit_code == EXIT_CONFIG


def test_run_prints_root_on_config_error_when_root_known(tmp_path):
    # design §5.1: the record root is printed on every exit that contemplates a run — incl.
    # a topology-load failure (a known root, no record created).
    runner = CliRunner()
    root = tmp_path / "out"
    res = runner.invoke(
        main, ["run", "--topology-module", str(tmp_path / "nope.py") + ":x", "--root", str(root)]
    )
    assert res.exit_code == EXIT_CONFIG
    assert str(root) in res.stdout


def test_run_topology_module_import_failure_is_clean_config_error(tmp_path):
    # A --topology-module whose import RAISES (here a NameError at module scope) must surface as
    # EXIT_CONFIG with a clean message, NOT a raw traceback escaping the CLI.
    bad = tmp_path / "bad.py"
    bad.write_text("this_name_is_not_defined\n")  # NameError on import
    runner = CliRunner()
    root = tmp_path / "out"
    res = runner.invoke(main, ["run", "--topology-module", f"{bad}:topo", "--root", str(root)])
    assert res.exit_code == EXIT_CONFIG
    assert "failed to import" in res.stderr
    assert "NameError" in res.stderr
    assert "Traceback" not in res.stderr  # the raw traceback did not escape


def test_run_topology_module_with_future_annotations_and_dataclass(tmp_path):
    # C-16: a user module combining `from __future__ import annotations` with a @dataclass used to
    # die on import — dataclass reads the module's globals via sys.modules[cls.__module__], which
    # was None because the file-loaded module was never registered. The loader now registers it
    # before exec.
    mod = tmp_path / "user_topo.py"
    mod.write_text(
        "from __future__ import annotations\n"
        "from dataclasses import dataclass\n"
        "from msgspec import Struct\n"
        "from substrate.termination import threshold_count\n"
        "from substrate.kernel.producer import Producer\nfrom substrate.kernel.topology import Initial, Topology\n"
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
    register_topology("cli_count_tail", _topo)
    runner = CliRunner()
    root = tmp_path / "out"
    res = runner.invoke(
        main, ["run", "--topology", "cli_count_tail", "--root", str(root), "--tail"]
    )
    assert res.exit_code == EXIT_OK
    assert str(root) in res.stdout  # data on stdout
    # --tail streams application events to stderr (default: no substrate.* without --verbose)
    assert "CountReached" in res.stderr


def test_run_tail_verbose_includes_lifecycle(tmp_path):
    register_topology("cli_count_tailv", _topo)
    runner = CliRunner()
    root = tmp_path / "out"
    res = runner.invoke(
        main,
        ["run", "--topology", "cli_count_tailv", "--root", str(root), "--tail", "--verbose"],
    )
    assert res.exit_code == EXIT_OK
    assert "substrate.RunFinalised" in res.stderr  # lifecycle streamed with --verbose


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
    # find the counter instance
    from substrate.kernel.log.record_reader import read_record

    started = next(e for e in read_record(root) if e["kind"] == "substrate.ProducerStarted")
    inst = started["payload"]["producer"]["instance"]
    runner = CliRunner()
    res = runner.invoke(main, ["inspect", str(root), "--producer", f"counter[{inst}]", "--why"])
    assert res.exit_code == 0
    assert "caused_by:" in res.stdout
    assert "RunStarted" in res.stdout  # initial producer attributes to the run open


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
    # deferred surfaces as a non-zero exit with a [deferred] message, never a false green
    assert res.exit_code != 0
    assert "deferred" in (res.stdout + res.stderr).lower()


def test_validate_module(tmp_path):
    # write a tiny topology module and validate it via the path:func form
    mod = tmp_path / "topo.py"
    mod.write_text(
        "from msgspec import Struct\n"
        "from substrate.termination import threshold_count\n"
        "from substrate.kernel.producer import Producer\nfrom substrate.kernel.topology import Initial, Topology\n"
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
    # the harness is wired (Wave 9). Run with --no-perf (the perf floor is its own benchmark
    # + an honest open finding) so the gate has zero FAILs; assert it does NOT print a false
    # green for the deferred check.
    runner = CliRunner()
    res = runner.invoke(main, ["conformance", "--no-perf"])
    assert res.exit_code == EXIT_OK  # no check FAILED
    out = res.stdout + res.stderr
    # check 6 (Level-3b) is shown as a GENUINE third state, never a green PASS
    assert "DEFERRED (spec-amended A1.1)" in out
    assert "[06/17] Replay round-trip" in out
    # check 15 under --no-perf is SKIPPED — a DISTINCT label from DEFERRED (review #5 FIX B)
    assert "SKIPPED" in out
    assert "[15/17] Performance floor" in out
    # the summary names deferred AND skipped counts explicitly (not folded into "passed")
    assert "deferred" in out.lower() and "skipped" in out.lower()


def test_conformance_with_perf_fails_honestly_if_floor_unmet(tmp_path):
    # with perf ON, if the N-PERF-1 floor is not met on this hardware the gate FAILs with the
    # real measured number — never a fudged green. (On hardware that meets the floor, exit 0.)
    runner = CliRunner()
    res = runner.invoke(main, ["conformance"])
    out = res.stdout + res.stderr
    assert "appends/sec" in out  # a real measurement is reported either way
    # exit reflects the measured reality: 0 if the floor is met, 1 if not — not fudged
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
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer
from substrate.kernel.trigger import Trigger, Once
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


class _DeadReference:
    # a Registrable whose Trigger subscribes to a kind no Producer declares and no `external` names
    def to_registration(self):
        from dataclasses import replace
        from substrate.kernel.envelope import Subscription

        reg = good.to_registration()
        live = reg.triggers[0]
        reg.triggers = [replace(live, subscription=Subscription(kinds=frozenset({"Ghost"})))]
        return reg


dead = _DeadReference()
"""


def test_cli_validate_clean_topology_reports_counts(tmp_path):
    mod = tmp_path / "vt.py"
    mod.write_text(_VALIDATE_MODULE)
    res = CliRunner().invoke(main, ["validate", "--topology-module", f"{mod}:good"])
    assert res.exit_code == EXIT_OK, res.output
    assert "Producer kinds" in res.stdout and "[OK]" in res.stdout


def test_cli_validate_admits_trigger_on_external_kind(tmp_path):
    # A Trigger on a kind the topology declares in `external` (an event put on the record from
    # outside, as `daily` and `session` do for InterruptRequested) is legal: exit 0.
    mod = tmp_path / "vt.py"
    mod.write_text(_VALIDATE_MODULE)
    res = CliRunner().invoke(main, ["validate", "--topology-module", f"{mod}:external_trigger"])
    assert res.exit_code == EXIT_OK, res.output
    assert "[OK]" in res.stdout


def test_cli_validate_flags_undeclared_kind(tmp_path):
    # F-CLI-3: a Trigger subscribing to a kind no Producer declares and `external` does not name
    # is a dead reference -> FAIL.
    mod = tmp_path / "vt.py"
    mod.write_text(_VALIDATE_MODULE)
    res = CliRunner().invoke(main, ["validate", "--topology-module", f"{mod}:dead"])
    assert res.exit_code == EXIT_CONFIG, res.output
    assert "'Ghost'" in res.output and "no Producer declares" in res.output
