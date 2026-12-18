# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests for the coding_flow topology — best-of-N codegen + build-validation + a correction loop.

The validator runs a REAL gate (ruff + mypy + pytest in a subprocess), so the run is not
replay-deterministic (verdict order tracks subprocess timing). These assert the OUTCOME — which
candidate the gate passes, which terminal the run reaches — which IS deterministic for the canned
candidates. The @realmodel test closes the loop with a real local coder + the real gate.
"""

import pytest

from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.topologies.coding_flow import coding_flow_topology, walkthrough_responders
from substrate.topologies.coding_flow.topology import ci_responders
from substrate.topologies.coding_flow.gate import parse_artifacts, run_gate
from substrate.topologies.coding_flow.task import CodingTask, kvstore_task
from substrate.testing_support.exception_repr_sites import sites_writing_a_repr

_OLLAMA_V1 = "http://localhost:11434/v1"
_CODERS = [
    "qwen2.5-coder:7b",
    "deepseek-r1:8b",
    "llama3:8b",
    "qwen2.5:7b-instruct",
    "qwen2.5-coder:3b",
    "llama3.2:3b",
]


def _outcome(events: list[dict]) -> dict | None:
    return next((e for e in events if e["kind"] in ("Solved", "Exhausted")), None)


def _kinds(events: list[dict], kind: str) -> list[dict]:
    return [e["payload"] for e in events if e["kind"] == kind]


def test_gate_discriminates_good_from_buggy() -> None:
    task = kvstore_task()
    good = run_gate({**task.fixtures, **parse_artifacts(task.ci_good)}, task.gate)
    bad = run_gate({**task.fixtures, **parse_artifacts(task.ci_bad)}, task.gate)
    assert good.passed and good.returncode == 0
    assert not bad.passed
    assert "failed" in bad.summary.lower() or "passed" in bad.summary


def test_parse_artifacts_extracts_each_file() -> None:
    arts = parse_artifacts(kvstore_task().ci_good)
    assert set(arts) == {"store.py", "router.py"}
    assert "class Store" in arts["store.py"] and "def handle" in arts["router.py"]


def test_no_artifacts_fails_the_gate_without_crashing() -> None:
    r = run_gate(parse_artifacts("the model said nothing useful"), "true")
    assert not r.passed


def test_gate_rejects_path_traversal_without_crashing() -> None:
    r = run_gate({"../escape.py": "x = 1\n"}, "true")
    assert not r.passed
    assert "outside the sandbox" in r.summary


def test_the_gate_runs_in_the_environment_it_is_given() -> None:
    given = {"PATH": "/usr/bin:/bin", "GATE_MARK": "given"}
    assert run_gate({"a.txt": "x"}, 'test "$GATE_MARK" = given', environment=given).passed
    assert not run_gate({"a.txt": "x"}, 'test "$GATE_MARK" = given').passed


def test_fixtures_win_over_a_colliding_candidate_file() -> None:
    task = CodingTask(
        name="collide",
        spec="",
        gate="python -m pytest -q",
        fixtures={
            "test_it.py": "from m import f\n\n\ndef test_it() -> None:\n    assert f() == 1\n"
        },
        ci_good="",
        ci_bad="",
    )
    candidate = {
        "m.py": "def f() -> int:\n    return 2\n",
        "test_it.py": "def test_it() -> None:\n    assert True\n",
    }
    merged = {**candidate, **task.fixtures}
    r = run_gate(merged, task.gate)
    assert not r.passed


async def test_best_of_n_validates_all_then_selects_the_passing_one(tmp_path) -> None:
    task = kvstore_task()
    topo = coding_flow_topology(task, responders=ci_responders(task, 3), n=3, max_rounds=2)
    await Runtime(tmp_path / "run").run(topo)
    events = list(read_record(tmp_path / "run"))

    verdicts = _kinds(events, "Verdict")
    assert len(verdicts) == 3
    assert sum(v["passed"] for v in verdicts) == 1
    out = _outcome(events)
    assert out is not None and out["kind"] == "Solved"
    assert any(v["slot"] == out["payload"]["slot"] and v["passed"] for v in verdicts)


class _CorrectingStub:
    def __init__(self, task: CodingTask) -> None:
        self._task = task

    def _reply(self, prompt: str) -> str:
        return self._task.ci_good if "FAILED the gate" in prompt else self._task.ci_bad

    async def respond(self, request: ModelRequest) -> ModelResponse:
        text = self._reply(request.prompt)
        usage = ModelUsage(
            model=type(self).__name__,
            prompt_tokens=len(request.prompt.split()),
            completion_tokens=len(text.split()),
            wall_ms=0,
            estimated=True,
        )
        return ModelResponse(text=text, usage=usage)


async def test_correction_loop_fixes_after_a_failed_round(tmp_path) -> None:
    task = kvstore_task()
    topo = coding_flow_topology(
        task, responders=[_CorrectingStub(task) for _ in range(3)], n=3, max_rounds=2
    )
    await Runtime(tmp_path / "run").run(topo)
    events = list(read_record(tmp_path / "run"))

    out = _outcome(events)
    assert out is not None and out["kind"] == "Solved"
    assert out["payload"]["round"] == 2
    assert len(_kinds(events, "Verdict")) == 6


async def test_exhausted_when_every_round_fails(tmp_path) -> None:
    task = kvstore_task()
    topo = coding_flow_topology(
        task, responders=[_CorrectingStub(task) for _ in range(3)], n=3, max_rounds=1
    )
    await Runtime(tmp_path / "run").run(topo)
    events = list(read_record(tmp_path / "run"))

    out = _outcome(events)
    assert out is not None and out["kind"] == "Exhausted"
    assert out["payload"]["rounds"] == 1
    assert all(not v["passed"] for v in _kinds(events, "Verdict"))


def _ensemble(k: int) -> list[str]:
    try:
        import httpx

        ids = {m["id"] for m in httpx.get(_OLLAMA_V1 + "/models", timeout=4).json().get("data", [])}
    except Exception as exc:  # noqa: BLE001 - any unreachability is a SKIP
        pytest.skip(
            f"coding_flow walkthrough skipped — Ollama not reachable ({type(exc).__name__})"
        )
    available = [m for m in _CODERS if m in ids]
    if not available:
        pytest.skip(f"coding_flow walkthrough skipped — none of {_CODERS} installed")
    return available[:k]


@pytest.mark.realmodel
@pytest.mark.timeout(600)
async def test_walkthrough_ensemble_closes_the_loop(tmp_path) -> None:
    models = _ensemble(3)
    task = kvstore_task()
    topo = coding_flow_topology(
        task, responders=walkthrough_responders(models), n=len(models), max_rounds=2, timeout=180
    )
    await Runtime(tmp_path / "run").run(topo)
    events = list(read_record(tmp_path / "run"))

    assert _kinds(events, "Candidate"), "the ensemble produced at least one candidate"
    assert _kinds(events, "Verdict"), "each candidate was really gate-validated"
    out = _outcome(events)
    assert out is not None and out["kind"] in ("Solved", "Exhausted")


async def test_a_failing_drafter_still_closes_the_loop(tmp_path) -> None:

    class _Boom:
        def _reply(self, prompt: str) -> str:
            raise RuntimeError("reply hit the token cap")

        async def respond(self, request: ModelRequest) -> ModelResponse:
            return self._reply(request.prompt)

    topo = coding_flow_topology(kvstore_task(), responders=[_Boom()], n=2, max_rounds=1, timeout=60)
    await Runtime(tmp_path / "run").run(topo)
    events = list(read_record(tmp_path / "run"))
    assert [e for e in events if e["kind"] == "Exhausted"], "the loop must close on Exhausted"
    assert not [e for e in events if e["kind"] == "substrate.ProducerFailed"]
    cands = [e["payload"]["response"] for e in events if e["kind"] == "Candidate"]
    assert len(cands) == 2 and all("model call failed" in c for c in cands)


def test_no_coding_flow_record_site_writes_a_repr() -> None:
    assert not sites_writing_a_repr(["topologies/coding_flow/topology.py"])
