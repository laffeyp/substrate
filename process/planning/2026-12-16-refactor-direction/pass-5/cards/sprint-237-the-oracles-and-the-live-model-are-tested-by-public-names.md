---
id: 237
status: pending
phase: 5
pass_kind: functional
---

# Sprint 237 — the oracles and the live model are tested by the library's public names

## scope

`test_assay_oracle.py` and `test_assay_realmodel.py` import the library by deprecated module paths, and one imports inside a function. They use `substrate`'s public names at the top, run a Topology by itself, and ask for a refusal with `pytest.raises`.

## prerequisites

- 013, 014 (change the imports), 182 (builds the loop of `test_assay_oracle.py` from `ToolLoop`), 223 (the oracles)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_assay_oracle.py`, as card 182 leaves it
- `research/tests/assay/test_assay_realmodel.py`, as card 014 leaves it
- `example_topologies/tool_loop/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test goes, and no assertion goes.
- The tests with a live model are still skipped when Ollama does not answer or a model is absent.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_oracle.py`
- `research/tests/assay/test_assay_realmodel.py`

### Edits

1. **`research/tests/assay/test_assay_oracle.py`**. Old:

```python
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from example_topologies.tool_loop import ToolLoop, scripted_step
from research.assay.oracle import (
    EXTERNAL_GRADER,
    LOG_PROJECTION,
    ExternalGraderOracle,
    LogProjectionOracle,
    Result,
)
from substrate_assays.assay_format import Verdict
from substrate_tools.calculator import CALCULATOR
```

New:

```python
import pytest

from example_topologies.tool_loop import ToolLoop, scripted_step
from research.assay.oracle import (
    EXTERNAL_GRADER,
    LOG_PROJECTION,
    ExternalGraderOracle,
    LogProjectionOracle,
    Result,
)
from substrate import read_record
from substrate_assays.assay_format import Verdict
from substrate_tools.calculator import CALCULATOR
```

Old:

```python
async def test_log_projection_oracle_grades_off_the_record(tmp_path):
    await Runtime(tmp_path / "run").run(ToolLoop(model_step=scripted_step(), tools=CALCULATOR))
```

New:

```python
async def test_log_projection_oracle_grades_off_the_record(tmp_path):
    await ToolLoop(model_step=scripted_step(), tools=CALCULATOR).run(tmp_path / "run")
```

Old:

```python
async def test_log_projection_oracle_is_a_pure_function_of_the_record(tmp_path):
    await Runtime(tmp_path / "run").run(ToolLoop(model_step=scripted_step(), tools=CALCULATOR))
```

New:

```python
async def test_log_projection_oracle_is_a_pure_function_of_the_record(tmp_path):
    await ToolLoop(model_step=scripted_step(), tools=CALCULATOR).run(tmp_path / "run")
```

Old:

```python
    assert r.passed is True
    try:
        setattr(r, "verdict", Verdict.FAIL)
        raised = False
    except (AttributeError, TypeError):
        raised = True
    assert raised
```

New:

```python
    assert r.passed is True
    with pytest.raises(AttributeError, match="immutable"):
        r.verdict = Verdict.FAIL
```

2. **`research/tests/assay/test_assay_realmodel.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a live Ollama model's token and latency counts reach its reply and the report."""

from __future__ import annotations

import httpx
import pytest
from msgspec import Struct

from research.assay import (
    BASELINE,
    PASS,
    Arm,
    Case,
    LogProjectionOracle,
    Suite,
    build_report,
    run_suite,
)
from substrate import Initial, Producer, Topology, all_completed
from substrate_language_models.model_call import ModelRequest, ModelUsage
from substrate_language_models.ollama.responder import OllamaResponder

pytestmark = pytest.mark.realmodel

_OLLAMA_V1 = "http://localhost:11434/v1"
_MODEL = "qwen2.5:7b-instruct"


@pytest.fixture
def model() -> str:
    try:
        served = httpx.get(_OLLAMA_V1 + "/models", timeout=4).json()
    except (httpx.HTTPError, ValueError) as error:
        pytest.skip(
            f"real-model assay skipped — Ollama not reachable ({type(error).__name__})"
        )
    if _MODEL not in {entry["id"] for entry in served.get("data") or []}:
        pytest.skip(f"real-model assay skipped — model(s) absent: {_MODEL}")
    return _MODEL


@pytest.mark.timeout(120)
async def test_metered_seam_captures_real_provider_accounting(model):
    responder = OllamaResponder(model, max_tokens=64)

    reply = await responder.respond(
        ModelRequest(prompt="In one short sentence, what is an append-only log?")
    )

    usage = reply.usage
    assert usage.estimated is False, (
        f"metered seam did not mark live usage as provider truth: {usage}"
    )
    assert usage.prompt_tokens > 0, f"no real prompt tokens from the provider: {usage}"
    assert usage.completion_tokens > 0, f"no real completion tokens from the provider: {usage}"
    assert usage.wall_ms > 0, f"no real inference latency from the provider: {usage}"
    assert usage.model == model
    assert reply.text.strip(), "the live model returned empty content"


class _Answer(Struct, frozen=True):
    text: str


def _metered_topology(model_name):
    async def answerer(_given):
        responder = OllamaResponder(model_name, max_tokens=32)
        reply = await responder.respond(ModelRequest(prompt="Reply with a single word: ready"))
        yield reply.usage
        yield _Answer(text=reply.text)

    producer = Producer(answerer, (ModelUsage, _Answer), deterministic=False)
    return Topology(
        producers=(producer,),
        initial=(Initial(producer, input=None),),
        termination=all_completed(),
    )


def _has_answered(envelopes):
    answers = [event["payload"]["text"] for event in envelopes if event["kind"] == _Answer.__name__]
    return bool(answers) and bool(str(answers[-1]).strip())


@pytest.mark.timeout(180)
async def test_assay_aggregates_real_usage_end_to_end(tmp_path, model):
    suite = Suite(
        name="realmodel-smoke",
        version="0.1",
        cases=(Case("c1", {}, True),),
        arms=(Arm(name="baseline", role=BASELINE, build=lambda _case: _metered_topology(model)),),
        oracle=LogProjectionOracle(extract=_has_answered, metric="produced_answer"),
        control_arm="baseline",
        primary_metric="produced_answer",
        null_rule="n/a (smoke test, single arm)",
    )

    report = build_report(suite, await run_suite(suite, tmp_path, trials=1))

    (arm,) = report.arms
    assert report.control_check.state == PASS
    assert arm.model_calls >= 1, "no model call landed on the record"
    assert arm.completion_tokens > 0, "no real completion tokens aggregated into the report"
    assert arm.estimated_usage is False, "real provider usage was mislabeled as a stand-in estimate"
```

3. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/tests/assay/test_assay_oracle.py research/tests/assay/test_assay_realmodel.py
```

### Content assertions

- `sh -c '! grep -nE "substrate\.(runtime|topology|producer|termination|record)|noqa" research/tests/assay/test_assay_oracle.py research/tests/assay/test_assay_realmodel.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/tests/assay/test_assay_oracle.py research/tests/assay/test_assay_realmodel.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_oracle.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest --collect-only -q research/tests/assay/test_assay_realmodel.py` returns 0

## observation contract

The oracle tests run the scripted tool loop into a record. The two tests with a model run at the close of the pass, or are skipped where Ollama does not answer.

## rules

- 9: `httpx` is in the extra `dev`, which every run of the tests installs, so it is imported at the top.
- 19: the skip is for an answer that does not come or cannot be read, where any error of the test's own code was read so too.
- 21: the library is used by the names it offers; a Topology runs itself.

## done criteria

Neither file names a deprecated path.

## notes

The fixture gives the model's name, so a test that needs the model cannot forget to ask for it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
