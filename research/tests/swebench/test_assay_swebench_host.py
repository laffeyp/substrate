# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the host backend picks only a file the repository holds, and edits that one."""

import pytest

from research.swebench import host
from research.swebench.host import pick_file, solve_on_host
from tests.support.model_call_stubs import Says

_KNOWN = ["src/flask/blueprints.py", "src/flask/app.py"]


class _Solves:
    async def respond(self, request):
        edit = (
            "# path: m.py\n<<<<<<< SEARCH\n    return x\n=======\n    return x + 1\n>>>>>>> REPLACE"
        )
        return await Says("m.py" if "Which ONE file" in request.prompt else edit).respond(request)


@pytest.mark.parametrize(
    ("answer", "picked"),
    [
        ("src/flask/blueprints.py", "src/flask/blueprints.py"),
        ("`src/flask/app.py`\nbecause...", "src/flask/app.py"),
        ("src/flask/made_up.py", None),
        ("", None),
    ],
)
def test_pick_file_keeps_only_a_real_repo_path(answer, picked):
    assert pick_file(Says(answer), "issue", _KNOWN) == picked


def test_the_edit_of_the_picked_file_is_the_patch(monkeypatch, git_repository):
    clone = git_repository({"m.py": b"def f(x):\n    return x\n"})
    monkeypatch.setattr(host, "host_clone", lambda _source, _commit: str(clone))

    patch = solve_on_host(
        {"instance_id": "a__a-1", "repo": "a/a", "base_commit": "c", "problem_statement": "i"},
        _Solves(),
    )

    assert "+    return x + 1" in patch
    assert not clone.exists()


def test_a_leaking_instance_is_refused_before_it_is_cloned():
    leaking = {"instance_id": "a__a-1", "FAIL_TO_PASS": ["tests/test_x.py::test_y"]}

    with pytest.raises(ValueError, match="a__a-1 is not firewall-screened"):
        solve_on_host(leaking, Says(""))
