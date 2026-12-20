# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that reviewers differ, and that the verdict cancels the slow ones."""

import pytest

from substrate.event.lifecycle import ProducerCancelled
from substrate_language_models.ollama.responder import OllamaResponder
from substrate.topologies.code_review import DEFAULT_ROLES, code_review_topology
from substrate.topologies.code_review.topology import CritiquePosted, VerdictRendered
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded

MODEL = "qwen2.5:7b-instruct"
CODE = """\
def get_user(name):
    q = "SELECT * FROM users WHERE name = '" + name + "'"
    rows = db.execute(q)
    out = []
    for r in rows:
        for s in rows:
            if r.id == s.id: out.append(r)
    return out"""


@pytest.mark.realmodel
@pytest.mark.timeout(300)
async def test_the_roles_differ_and_the_verdict_cancels_who_is_still_at_work(tmp_path):
    require_models(MODEL)
    review = code_review_topology(
        CODE,
        responders={role: OllamaResponder(MODEL, max_tokens=256) for role in DEFAULT_ROLES},
        judge=OllamaResponder(MODEL, max_tokens=256),
        quorum=3,
        slow_roles=frozenset({"correctness", "clarity"}),
        linger_seconds=8.0,
    )

    await review.run(tmp_path)

    critiques = recorded(tmp_path, CritiquePosted)
    assert len({critique.summary.lower() for critique in critiques}) >= 2
    assert len(recorded(tmp_path, VerdictRendered)) == 1
    assert len(recorded(tmp_path, ProducerCancelled)) >= 1
