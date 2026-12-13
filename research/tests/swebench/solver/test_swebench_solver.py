# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""End-to-end observation contract for `swebench_repair_topology` (LOCALIZE -> best-of-N REPAIR ->
emit the first applied patch) on a FIXTURE repo with deterministic responders. The record is the
observable: a SelectedPatch with the resolving diff and a RepairSummary come out the far end, and a
model failure in either model-calling phase records ProducerFailed with no SelectedPatch (the
2026-08-09 halt-on-error contract). Sprint 451 removed the retired test-selection topology and the
tests that drove only it."""

import subprocess
from pathlib import Path

from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from research.swebench.solver.assemble import swebench_repair_topology

_FIX = "# path: m.py\n<<<<<<< SEARCH\n    return x\n=======\n    return x + 1\n>>>>>>> REPLACE\n"


def _fixture_repo(tmp_path: Path) -> str:
    d = str(tmp_path / "repo")
    Path(d).mkdir()
    (Path(d) / "m.py").write_text("def f(x):\n    return x\n")
    (Path(d) / "README.md").write_text("a fixture\n")
    for args in (
        ["git", "-C", d, "init", "-q"],
        ["git", "-C", d, "config", "user.email", "t@t"],
        ["git", "-C", d, "config", "user.name", "t"],
        ["git", "-C", d, "add", "-A"],
        ["git", "-C", d, "commit", "-qm", "base"],
    ):
        subprocess.run(args, capture_output=True, check=True)
    return d


class _SolverResponder:
    def _reply(self, prompt: str) -> str:
        return "m.py\n" if "suspect file" in prompt else _FIX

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


def _repair(responders, base, n=2):
    return swebench_repair_topology(
        responders=responders,
        base_checkout=base,
        issue="make f(x) return x + 1",
        repo_skeleton="m.py\nREADME.md",
        known_files={"m.py", "README.md"},
        n=n,
        max_rounds=1,
    )


def _summary(events):
    s = [e["payload"] for e in events if e["kind"] == "RepairSummary"]
    return s[0] if s else None


async def test_repair_topology_emits_selected_outcome(tmp_path) -> None:  # type: ignore[no-untyped-def]
    await Runtime(tmp_path / "run").run(
        _repair([_SolverResponder() for _ in range(2)], _fixture_repo(tmp_path))
    )
    events = list(read_record(tmp_path / "run"))
    selected = [e["payload"] for e in events if e["kind"] == "SelectedPatch"]
    summary = _summary(events)
    assert len(selected) == 1 and "+    return x + 1" in selected[0]["model_patch"]
    assert summary is not None and summary["outcome"] == "selected"
    assert summary["selected_slot"] >= 0 and summary["applied"] >= 1 and summary["localized"] == 1


class _BadEditResponder:
    def _reply(self, prompt: str) -> str:
        if "suspect file" in prompt:
            return "m.py\n"
        return "# path: m.py\n<<<<<<< SEARCH\nNOPE NOT IN FILE\n=======\nx\n>>>>>>> REPLACE\n"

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


async def test_repair_topology_no_applicable_edit_outcome(tmp_path) -> None:  # type: ignore[no-untyped-def]
    await Runtime(tmp_path / "run").run(
        _repair([_BadEditResponder() for _ in range(2)], _fixture_repo(tmp_path))
    )
    events = list(read_record(tmp_path / "run"))
    summary = _summary(events)
    assert summary is not None and summary["outcome"] == "no_applicable_edit"
    assert summary["localized"] == 1 and summary["applied"] == 0 and summary["selected_slot"] == -1
    assert not any(e["kind"] == "SelectedPatch" for e in events)


class _NoLocResponder:
    def _reply(self, prompt: str) -> str:
        if "suspect file" in prompt:
            return "no idea which file\n"
        return "# path: m.py\n<<<<<<< SEARCH\nNOPE NOT IN FILE\n=======\nx\n>>>>>>> REPLACE\n"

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


async def test_repair_topology_no_localization_outcome(tmp_path) -> None:  # type: ignore[no-untyped-def]
    await Runtime(tmp_path / "run").run(
        _repair([_NoLocResponder() for _ in range(2)], _fixture_repo(tmp_path))
    )
    summary = _summary(list(read_record(tmp_path / "run")))
    assert (
        summary is not None
        and summary["outcome"] == "no_localization"
        and summary["localized"] == 0
    )


class _DyingDrafter:
    def _reply(self, prompt: str) -> str:
        if "suspect file" in prompt:
            return "m.py\n"
        raise RuntimeError("model died")

    async def respond(self, request: ModelRequest) -> ModelResponse:
        return self._reply(request.prompt)


async def test_drafter_model_error_records_producer_failed(tmp_path) -> None:  # type: ignore[no-untyped-def]
    base = _fixture_repo(tmp_path)
    topo = _repair([_DyingDrafter() for _ in range(2)], base)
    await Runtime(tmp_path / "run").run(topo)
    events = list(read_record(tmp_path / "run"))
    assert any(e["kind"] == "substrate.ProducerFailed" for e in events), (
        "drafter model error must record ProducerFailed, not a silent failed Candidate"
    )
    assert not any(e["kind"] == "SelectedPatch" for e in events)


class _DyingLocalizer:
    def _reply(self, prompt: str) -> str:
        raise RuntimeError("localizer model died")

    async def respond(self, request: ModelRequest) -> ModelResponse:
        return self._reply(request.prompt)


async def test_localizer_model_error_records_producer_failed(tmp_path) -> None:  # type: ignore[no-untyped-def]
    base = _fixture_repo(tmp_path)
    topo = _repair([_DyingLocalizer() for _ in range(2)], base)
    await Runtime(tmp_path / "run").run(topo)
    events = list(read_record(tmp_path / "run"))
    assert any(e["kind"] == "substrate.ProducerFailed" for e in events), (
        "localizer model error must record ProducerFailed, not silent empty SuspectFiles"
    )
    assert not any(e["kind"] == "SuspectFiles" and e["payload"]["files"] == [] for e in events), (
        "no fake empty-SuspectFiles cover for a real crash"
    )
    assert not any(e["kind"] == "SelectedPatch" for e in events)
