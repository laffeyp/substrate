# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Observation contract for research_sweep (sprint 139, application-parity W1.3).

CI: DeterministicResponders drive the map-reduce reproducibly, no network. Asserts the fan-out
(one reader per document), the fan-in (critic once all findings land), the reduce (synthesizer
once), read-only gather, and no lifecycle-kind collisions — on the application's own record.
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.topologies.applications import gather, research_sweep_topology


def test_gather_is_readonly_and_bounded(tmp_path: Path) -> None:
    a = tmp_path / "a.md"
    a.write_text("alpha content")
    b = tmp_path / "b.md"
    b.write_text("beta content")
    docs = gather([a, b])
    assert docs == [("a.md", "alpha content"), ("b.md", "beta content")]
    assert a.read_text() == "alpha content" and b.read_text() == "beta content"


def test_map_critique_reduce(tmp_path: Path) -> None:
    documents = [("a.md", "the sky is blue"), ("b.md", "grass is green"), ("c.md", "snow is white")]
    topo = research_sweep_topology(
        "what colors are mentioned?",
        documents,
        reader=DeterministicResponder(seed=0),
        critic=DeterministicResponder(seed=1),
        synthesizer=DeterministicResponder(seed=2),
    )
    result = asyncio.run(Runtime(tmp_path / "run").run(topo))
    events = list(read_record(tmp_path / "run"))
    kinds = [e["kind"] for e in events]

    assert result.status == "finalised"
    assert kinds.count("ReadRequest") == 3
    assert kinds.count("Finding") == 3
    sources = {e["payload"]["source"] for e in events if e["kind"] == "Finding"}
    assert sources == {"a.md", "b.md", "c.md"}
    assert kinds.count("Gaps") == 1
    assert kinds.count("Synthesis") == 1
    assert kinds.index("Gaps") > max(i for i, k in enumerate(kinds) if k == "Finding")
    assert kinds.index("Synthesis") > kinds.index("Gaps")
    assert kinds[-1] == "substrate.RunFinalised"
    assert kinds.count("ModelUsage") == 5
    known = {"ReadRequest", "Finding", "Gaps", "Synthesis", "ModelUsage"}
    assert not any(k not in known and not k.startswith("substrate.") for k in kinds)


def _stub_response(responder: object, text: str, prompt: str) -> ModelResponse:
    return ModelResponse(
        text=text,
        usage=ModelUsage(
            model=type(responder).__name__,
            prompt_tokens=len(prompt.split()),
            completion_tokens=len(text.split()),
            wall_ms=0,
            estimated=True,
        ),
    )


class _FailingReader:
    def _reply(self, prompt: str) -> str:
        raise RuntimeError("model unreachable")

    async def respond(self, request: ModelRequest) -> ModelResponse:
        text = self._reply(request.prompt)
        return _stub_response(self, text, request.prompt)


class _SpyResponder:
    def __init__(self, reply: str = "noted") -> None:
        self.prompts: list[str] = []
        self._reply = reply

    def _say(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return self._reply

    async def respond(self, request: ModelRequest) -> ModelResponse:
        return _stub_response(self, self._say(request.prompt), request.prompt)


def test_the_question_and_the_document_reach_the_reader(tmp_path: Path) -> None:
    spy = _SpyResponder(reply="the sky is blue")
    topo = research_sweep_topology(
        "which colors are named?",
        [("sky.md", "the sky is azure today")],
        reader=spy,
        critic=DeterministicResponder(seed=1),
        synthesizer=DeterministicResponder(seed=2),
    )
    asyncio.run(Runtime(tmp_path / "run").run(topo))
    assert len(spy.prompts) == 1
    assert "which colors are named?" in spy.prompts[0]
    assert "azure" in spy.prompts[0]


def test_the_synthesizer_receives_the_findings(tmp_path: Path) -> None:
    reader = _SpyResponder(reply="mentions the color crimson")
    synth = _SpyResponder(reply="crimson is named")
    topo = research_sweep_topology(
        "which colors?",
        [("a.md", "text a"), ("b.md", "text b")],
        reader=reader,
        critic=DeterministicResponder(seed=1),
        synthesizer=synth,
    )
    asyncio.run(Runtime(tmp_path / "run").run(topo))
    assert len(synth.prompts) == 1
    assert "crimson" in synth.prompts[0]


def test_an_empty_read_becomes_the_no_contribution_marker(tmp_path: Path) -> None:
    topo = research_sweep_topology(
        "q",
        [("a.md", "content")],
        reader=_SpyResponder(reply="   "),
        critic=DeterministicResponder(seed=1),
        synthesizer=DeterministicResponder(seed=2),
    )
    asyncio.run(Runtime(tmp_path / "run").run(topo))
    events = list(read_record(tmp_path / "run"))
    note = next(e["payload"]["note"] for e in events if e["kind"] == "Finding")
    assert note == "(no contribution)"


def test_gather_truncates_a_large_document_with_a_marker(tmp_path: Path) -> None:
    big = tmp_path / "big.md"
    big.write_text("x" * 20_000)
    (source, content) = gather([big])[0]
    assert len(content) < 20_000
    assert "truncated" in content


def test_gather_missing_path_raises_not_swallowed(tmp_path: Path) -> None:
    import pytest

    with pytest.raises(FileNotFoundError):
        gather([tmp_path / "does-not-exist.md"])


def test_empty_document_set_raises_not_silent_no_answer() -> None:
    import pytest

    with pytest.raises(ValueError, match="empty"):
        research_sweep_topology(
            "q",
            [],
            reader=DeterministicResponder(seed=0),
            critic=DeterministicResponder(seed=1),
            synthesizer=DeterministicResponder(seed=2),
        )


def test_a_failed_reader_still_synthesizes_not_a_silent_no_answer(tmp_path: Path) -> None:
    documents = [("a.md", "sky is blue"), ("b.md", "grass is green"), ("c.md", "snow is white")]
    topo = research_sweep_topology(
        "what colors?",
        documents,
        reader=_FailingReader(),
        critic=DeterministicResponder(seed=1),
        synthesizer=DeterministicResponder(seed=2),
    )
    result = asyncio.run(Runtime(tmp_path / "run").run(topo))
    events = list(read_record(tmp_path / "run"))
    kinds = [e["kind"] for e in events]

    assert result.status == "finalised"
    assert kinds.count("Finding") == 3
    assert all("read failed" in e["payload"]["note"] for e in events if e["kind"] == "Finding")
    assert kinds.count("Synthesis") == 1


def test_a_failed_critic_still_reaches_synthesis(tmp_path: Path) -> None:
    documents = [("a.md", "sky is blue"), ("b.md", "grass is green")]
    topo = research_sweep_topology(
        "what colors?",
        documents,
        reader=DeterministicResponder(seed=0),
        critic=_FailingReader(),
        synthesizer=DeterministicResponder(seed=2),
    )
    result = asyncio.run(Runtime(tmp_path / "run").run(topo))
    events = list(read_record(tmp_path / "run"))
    kinds = [e["kind"] for e in events]
    assert result.status == "finalised"
    assert kinds.count("Gaps") == 1
    assert any("critic failed" in e["payload"]["note"] for e in events if e["kind"] == "Gaps")
    assert kinds.count("Synthesis") == 1


def test_a_failed_synthesizer_still_finalises_with_a_marker(tmp_path: Path) -> None:
    documents = [("a.md", "sky is blue"), ("b.md", "grass is green")]
    topo = research_sweep_topology(
        "what colors?",
        documents,
        reader=DeterministicResponder(seed=0),
        critic=DeterministicResponder(seed=1),
        synthesizer=_FailingReader(),
    )
    result = asyncio.run(Runtime(tmp_path / "run").run(topo))
    events = list(read_record(tmp_path / "run"))
    kinds = [e["kind"] for e in events]
    assert result.status == "finalised"
    assert kinds.count("Synthesis") == 1
    assert any(
        "synthesis failed" in e["payload"]["text"] for e in events if e["kind"] == "Synthesis"
    )
