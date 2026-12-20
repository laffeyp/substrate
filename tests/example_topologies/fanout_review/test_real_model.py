# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that the roles see different faults in one change, and a judge decides."""

import subprocess

import pytest

from example_topologies.fanout_review.command_line import main
from substrate_language_models.model_call import ModelUsage
from example_topologies.code_review.topology import CritiquePosted, VerdictRendered
from tests.support.ollama_models import require_models
from example_topologies.recorded_events import recorded

MODEL = "qwen2.5:7b-instruct"
NEW_FILE = """\
def get_user(name):
    q = "SELECT * FROM users WHERE name = '" + name + "'"
    rows = db.execute(q)
    out = []
    for r in rows:
        for s in rows:
            if r.id == s.id: out.append(r)
    return out
"""


@pytest.mark.realmodel
@pytest.mark.timeout(300)
def test_the_roles_differ_and_a_judge_decides(tmp_path):
    require_models(MODEL)
    git = ["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run([*git, "init", "-q"], check=True)
    subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "init"], check=True)
    (tmp_path / "users.py").write_text(NEW_FILE)
    run = tmp_path / "run"

    main(["--model", MODEL, "--repository", str(tmp_path), "--ref", "HEAD", "--root", str(run)])

    critiques = recorded(run, CritiquePosted)
    assert len({critique.summary.lower() for critique in critiques}) >= 2
    assert len(recorded(run, VerdictRendered)) == 1
    assert {usage.model for usage in recorded(run, ModelUsage)} == {MODEL}
