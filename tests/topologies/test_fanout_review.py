# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Observation contract for fanout_review (sprint 137).

CI path: a throwaway git repo gives `changed_files` a real diff; DeterministicResponders drive
the panel so the record is reproducible with no network. Asserts the diff is gathered read-only,
the panel reviews it, the quorum fires the judge, and the run finalises — the application's own
record is the evidence.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.topologies.applications import changed_files, fanout_review_topology
from substrate.agents.patterns.code_review import DEFAULT_ROLES


def _repo_with_change(root: Path) -> Path:
    repo = root / "repo"
    repo.mkdir()
    for cmd in (
        ["git", "init", "-q", str(repo)],
        ["git", "-C", str(repo), "config", "user.email", "t@t"],
        ["git", "-C", str(repo), "config", "user.name", "t"],
    ):
        subprocess.run(cmd, check=True)
    (repo / "calc.py").write_text("def divide(a, b):\n    return a / b\n")
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", "init"], check=True)
    (repo / "calc.py").write_text("def divide(a, b):\n    return a / b  # no zero guard\n")
    return repo


def test_changed_files_gathers_the_diff_readonly(tmp_path: Path) -> None:
    repo = _repo_with_change(tmp_path)
    diff = changed_files(repo, ref="HEAD")
    assert "calc.py" in diff and "no zero guard" in diff
    status = subprocess.run(
        ["git", "-C", str(repo), "status", "--porcelain"], capture_output=True, text=True
    ).stdout
    assert "calc.py" in status


def test_changed_files_includes_new_untracked_files(tmp_path: Path) -> None:
    repo = _repo_with_change(tmp_path)
    (repo / "new_module.py").write_text(
        "def leak(password):\n    print(password)  # new file bug\n"
    )
    diff = changed_files(repo, ref="HEAD")
    assert "calc.py" in diff and "no zero guard" in diff
    assert "new_module.py" in diff and "new file bug" in diff


def test_changed_files_empty_diff_is_a_marker_not_a_crash(tmp_path: Path) -> None:
    repo = _repo_with_change(tmp_path)
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", "change"], check=True)
    diff = changed_files(repo, ref="HEAD")
    assert "no changes" in diff.lower()


def test_fanout_review_reviews_the_diff_and_finalises(tmp_path: Path) -> None:
    repo = _repo_with_change(tmp_path)
    responders = {r: DeterministicResponder(seed=i) for i, r in enumerate(DEFAULT_ROLES)}
    topo = fanout_review_topology(
        repo,
        ref="HEAD",
        responders=responders,
        judge=DeterministicResponder(seed=99),
        quorum=3,
    )
    import asyncio

    result = asyncio.run(Runtime(tmp_path / "run").run(topo))
    assert result.status == "finalised"
    events = list(read_record(tmp_path / "run"))
    kinds = [e["kind"] for e in events]

    assert kinds.count("CritiquePosted") == len(DEFAULT_ROLES)
    assert "VerdictRendered" in kinds
    verdict = next(e for e in events if e["kind"] == "VerdictRendered")
    assert verdict["payload"]["n_critiques"] >= 3
    assert kinds[-1] == "substrate.RunFinalised"
    assert kinds.count("ModelUsage") >= len(DEFAULT_ROLES)
    subjects = [e for e in events if e["kind"] == "ReviewSubject"]
    assert len(subjects) == 1 and "no zero guard" in subjects[0]["payload"]["content"]
    assert not any(
        k not in {"CritiquePosted", "VerdictRendered", "ModelUsage", "ReviewSubject"}
        and not k.startswith("substrate.")
        for k in kinds
    )


def test_a_narrow_panel_still_adjudicates(tmp_path: Path) -> None:
    import asyncio

    repo = _repo_with_change(tmp_path)
    roles = ("security", "correctness")
    responders = {r: DeterministicResponder(seed=i) for i, r in enumerate(roles)}
    topo = fanout_review_topology(
        repo,
        ref="HEAD",
        responders=responders,
        judge=DeterministicResponder(seed=99),
        roles=roles,
    )
    result = asyncio.run(Runtime(tmp_path / "run").run(topo))
    kinds = [e["kind"] for e in read_record(tmp_path / "run")]
    assert result.status == "finalised"
    assert kinds.count("CritiquePosted") == 2
    assert "VerdictRendered" in kinds


class _SpyResponder:
    def __init__(self, reply: str = "looks fine") -> None:
        self.prompts: list[str] = []
        self._reply = reply

    def _say(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return self._reply

    async def respond(self, request: ModelRequest) -> ModelResponse:
        text = self._say(request.prompt)
        return ModelResponse(
            text=text,
            usage=ModelUsage(
                model=type(self).__name__,
                prompt_tokens=len(request.prompt.split()),
                completion_tokens=len(text.split()),
                wall_ms=0,
                estimated=True,
            ),
        )


def test_the_gathered_diff_reaches_the_reviewers(tmp_path: Path) -> None:
    import asyncio

    repo = _repo_with_change(tmp_path)
    roles = ("security", "correctness")
    responders = {r: _SpyResponder() for r in roles}
    topo = fanout_review_topology(
        repo,
        ref="HEAD",
        responders=responders,
        judge=DeterministicResponder(seed=99),
        roles=roles,
    )
    asyncio.run(Runtime(tmp_path / "run").run(topo))
    for role, spy in responders.items():
        assert spy.prompts, f"{role} reviewer was never called"
        assert any("no zero guard" in p for p in spy.prompts), f"{role} did not see the diff"


def test_changed_files_truncates_a_huge_diff_with_a_marker(tmp_path: Path) -> None:
    repo = _repo_with_change(tmp_path)
    (repo / "big.py").write_text("# " + "y" * 30_000 + "\n")
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", "big"], check=True)
    (repo / "big.py").write_text("# " + "z" * 30_000 + "\n")
    diff = changed_files(repo, ref="HEAD")
    assert len(diff) < 30_000
    assert "truncated" in diff


def test_non_repo_path_raises_not_swallowed(tmp_path: Path) -> None:
    with pytest.raises(subprocess.CalledProcessError):
        changed_files(tmp_path / "not-a-repo", ref="HEAD")
