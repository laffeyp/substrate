# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the order of a research sweep, what each model is shown, and what a failure leaves."""

import msgspec
import pytest

from example_topologies.prompts import prompt_environment
from example_topologies.research_sweep import Document, Finding, Gaps, ResearchSweep, Synthesis
from substrate import read_record
from substrate_language_models.model_call import ModelUsage
from tests.support.echoing_model import Echoes
from tests.support.model_call_stubs import Raises, Says
from example_topologies.recorded_events import recorded
from tests.support.trigger_firings import firings

QUESTION = "which colors are named?"
DOCUMENTS = (Document("sky.md", "the sky is azure"), Document("grass.md", "grass is green"))


def _sweep(documents=DOCUMENTS, **models):
    stand_ins = {"reader": Says("read"), "critic": Says("gap"), "synthesizer": Says("answer")}
    prompts = prompt_environment("example_topologies.research_sweep")
    return ResearchSweep(QUESTION, documents, **{**stand_ins, **models}, prompts=prompts)


async def test_every_document_is_read_then_criticized_then_answered(tmp_path):
    result = await _sweep().run(tmp_path)

    kinds = [event["kind"] for event in read_record(tmp_path)]
    own = [kind for kind in kinds if kind in ("Finding", "Gaps", "Synthesis")]
    assert own == ["Finding", "Finding", "Gaps", "Synthesis"]
    sources = {finding.source for finding in recorded(tmp_path, Finding)}
    assert sources == {"sky.md", "grass.md"}
    assert len(recorded(tmp_path, ModelUsage)) == 4
    assert result.status == "finalised"


async def test_the_critic_starts_once_with_every_finding(tmp_path):
    await _sweep().run(tmp_path)

    (fired,) = firings(list(read_record(tmp_path)), "criticize-ready-on-finding")
    shown = msgspec.convert(fired["payload"]["resolved_input"]["findings"], list[Finding])
    assert shown == recorded(tmp_path, Finding)


async def test_a_reader_is_shown_the_question_and_its_document(tmp_path):
    await _sweep(DOCUMENTS[:1], reader=Echoes()).run(tmp_path)

    (finding,) = recorded(tmp_path, Finding)
    assert finding.note.startswith(f"Research question: {QUESTION}\n")
    assert finding.note.endswith("SOURCE sky.md:\nthe sky is azure")


async def test_the_critic_is_shown_the_findings(tmp_path):
    await _sweep(reader=Says("a color"), critic=Echoes()).run(tmp_path)

    (gaps,) = recorded(tmp_path, Gaps)
    assert "- sky.md: a color\n" in gaps.note
    assert "- grass.md: a color\n" in gaps.note


async def test_the_synthesizer_is_shown_the_findings_and_the_gaps(tmp_path):
    await _sweep(reader=Says("a color"), synthesizer=Echoes()).run(tmp_path)

    (synthesis,) = recorded(tmp_path, Synthesis)
    assert "- sky.md: a color\n" in synthesis.text
    assert "Known gaps: gap\n" in synthesis.text


async def test_an_empty_answer_is_recorded_as_one(tmp_path):
    blank = Says("   ")

    await _sweep(DOCUMENTS[:1], reader=blank, critic=blank, synthesizer=blank).run(tmp_path)

    assert recorded(tmp_path, Finding)[0].note == "(no contribution)"
    assert recorded(tmp_path, Gaps) == [Gaps(note="(no gaps named)")]
    assert recorded(tmp_path, Synthesis) == [Synthesis(text="(empty synthesis)")]


async def test_a_model_that_fails_leaves_what_failed_and_the_sweep_goes_on(tmp_path):
    failing = Raises()

    result = await _sweep(reader=failing, critic=failing, synthesizer=failing).run(tmp_path)

    notes = [finding.note for finding in recorded(tmp_path, Finding)]
    assert notes == ["(read failed: RuntimeError)"] * 2
    assert recorded(tmp_path, Gaps) == [Gaps(note="(critic failed: RuntimeError)")]
    assert recorded(tmp_path, Synthesis) == [Synthesis(text="(synthesis failed: RuntimeError)")]
    assert recorded(tmp_path, ModelUsage) == []
    assert result.status == "finalised"


def test_a_sweep_over_no_documents_is_refused():
    with pytest.raises(ValueError, match="`documents` is empty"):
        _sweep(())
