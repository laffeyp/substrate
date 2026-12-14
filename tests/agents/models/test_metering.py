# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""ModelUsage at the Responder seam — Sprint 1 of the objective-validation layer.

The matched-compute comparison the benchmarking layer rests on needs per-model-call token/latency
data, and the seam used to discard it (`OllamaResponder._content` kept only `message.content`).
These tests cover the seam in three regimes, all WITHOUT a network:

  - the deterministic stand-in derives stable usage (so a CI record stays byte-identical), verified
    end-to-end by emitting a ModelUsage event from a Producer and reading it back off the record;
  - the Ollama accounting parser reads prompt_eval_count / eval_count / total_duration off a literal
    /api/chat response dict (no daemon needed — the parse is a pure static method);
  - two runs of the metered topology are byte-identical (the derived usage did not break
    determinism).

The real-provider path (OllamaResponder.respond against a live daemon) is exercised in the
gated @realmodel walkthroughs, not here — the same dual-mode boundary every topology uses.
"""

from msgspec import Struct

from substrate.termination.recipes import all_completed
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.record.projections.divergence import first_divergence
from substrate.models.model_call import ModelRequest
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.ollama.responder import OllamaResponder
from substrate.models.model_call import ModelUsage

_PROMPT = "compute the joint cost"


class _Answer(Struct, frozen=True):
    text: str


def _metered_topology(seed: int = 0):
    responder = DeterministicResponder(seed=seed)

    async def model(_inp):
        _resp = await responder.respond(ModelRequest(prompt=_PROMPT))
        text, usage = _resp.text, _resp.usage
        yield usage
        yield _Answer(text=text)

    producer = Producer(model, (ModelUsage, _Answer), deterministic=True)
    return Topology(
        producers=(producer,),
        initial=(Initial(producer, input=None),),
        termination=all_completed(),
    )


async def test_model_usage_lands_on_the_record(tmp_path):
    result = await Runtime(tmp_path / "run").run(_metered_topology())
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    usage = [e for e in envs if e["kind"] == "ModelUsage"]
    assert len(usage) == 1
    p = usage[0]["payload"]
    assert p["prompt_tokens"] == len(_PROMPT.split()) == 4
    assert p["completion_tokens"] == 1
    assert p["wall_ms"] == 0
    assert p["model"] == "DeterministicResponder"
    assert p["estimated"] is True
    kinds = [e["kind"] for e in envs]
    assert kinds.index("ModelUsage") < kinds.index("_Answer")


async def test_metered_topology_is_deterministic(tmp_path):
    await Runtime(tmp_path / "a").run(_metered_topology())
    await Runtime(tmp_path / "b").run(_metered_topology())
    assert first_divergence(tmp_path / "a", tmp_path / "b") is None


async def test_respond_to_returns_stable_usage():
    r = DeterministicResponder(seed=7)
    _r1 = await r.respond(ModelRequest(prompt=_PROMPT))
    text1, u1 = _r1.text, _r1.usage
    _r2 = await r.respond(ModelRequest(prompt=_PROMPT))
    text2, u2 = _r2.text, _r2.usage
    assert text1 == text2
    assert u1 == u2
    assert u1.prompt_tokens == 4 and u1.wall_ms == 0 and u1.estimated is True
    assert u1.total_tokens() == u1.prompt_tokens + u1.completion_tokens


def test_ollama_usage_parse_reads_the_discarded_fields():
    data = {
        "model": "llama3.2:1b",
        "message": {"role": "assistant", "content": "20"},
        "prompt_eval_count": 137,
        "eval_count": 12,
        "prompt_eval_duration": 400_000_000,
        "eval_duration": 2_000_000_000,
        "load_duration": 5_000_000_000,
        "total_duration": 7_400_000_000,
        "done": True,
    }
    usage = OllamaResponder._usage(data, "llama3.2:1b")
    assert usage.model == "llama3.2:1b"
    assert usage.prompt_tokens == 137
    assert usage.completion_tokens == 12
    assert usage.wall_ms == 2400
    assert usage.estimated is False
    assert OllamaResponder("m")._content(data) == "20"


def test_ollama_usage_parse_falls_back_to_total_duration_without_eval_phases():
    usage = OllamaResponder._usage({"total_duration": 1_500_000_000, "eval_count": 3}, "m")
    assert usage.wall_ms == 1500 and usage.completion_tokens == 3


def test_ollama_usage_parse_degrades_on_missing_fields():
    usage = OllamaResponder._usage({"message": {"content": "x"}}, "m")
    assert usage.prompt_tokens == 0 and usage.completion_tokens == 0 and usage.wall_ms == 0
