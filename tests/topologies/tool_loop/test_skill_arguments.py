# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 435 — the skill tool (typed `SkillArgs`) and the run/build/review passthrough tools
(loose all-`Any` Structs) read their args as Structs.

For each tool the tables pin what the pre-seam list body produced: the recorded `ToolCall.args` from
`parse_tool_call`, and the body outcome (the decoded `ToolResult` payload, or the exception type and
text) plus every call the body made to what it fronts. The passthrough tools run wrong-shape inputs
(a stringified number where the body coerces, a bare string, a malformed field), the class sprint
434's strict typing broke.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import msgspec
import pytest

from substrate.session import skills as new_skills
from substrate.session.skills import SkillArgs
from substrate.agents.tools.tool_arguments import (
    arguments_schema,
    ollama_tools,
    required_parameters,
    schema_for,
)

from tests.support.tool_argument_calls import decoded_outcome, recorded_arguments
from tests.support.tool_argument_tables import pair, table_rows


@pytest.fixture(autouse=True)
def _no_shipped_skills(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(new_skills, "_shipped_skills_dir", lambda: tmp_path / "no-shipped-skills")


# ---------------------------------------------------------------- skill


def _skill_repo(tmp_path: Path) -> Path:
    d = tmp_path / ".substrate" / "skills" / "polish"
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text("---\nname: polish\ndescription: tidy prose\n---\nbody\n")
    return tmp_path


def test_skill_schema_is_the_args_schema(tmp_path: Path) -> None:
    tool = new_skills.make_skill_tool(_skill_repo(tmp_path))
    assert tool.args_type is SkillArgs
    assert tool.schema == {
        "type": "object",
        "properties": {"name": {"type": "string"}},
        "required": ["name"],
    }
    assert arguments_schema(SkillArgs) == tool.schema
    suite = {"skill": tool}
    assert schema_for("skill", suite) == tool.schema
    shown = next(t["function"]["parameters"] for t in ollama_tools(suite))
    assert msgspec.json.encode(shown) == msgspec.json.encode(tool.schema)
    assert tool.describe == (
        "skill(name) -> the full guide for a named task; load one only when the user asks for "
        "it. Available: polish: tidy prose"
    )


_SKILL_CASES = table_rows("skill_and_runs", "skill_cases", result=pair)


@pytest.mark.parametrize(
    ("named", "args", "result"), _SKILL_CASES, ids=[str(c[0]) for c in _SKILL_CASES]
)
def test_skill_pinned(tmp_path: Path, named: dict[str, Any], args: list[Any], result: Any) -> None:
    suite = {"skill": new_skills.make_skill_tool(_skill_repo(tmp_path))}
    assert recorded_arguments("skill", named, suite) == args
    assert decoded_outcome(suite["skill"], args) == result


def test_skill_bare_list_and_missing_name(tmp_path: Path) -> None:
    tool = new_skills.make_skill_tool(_skill_repo(tmp_path))
    assert decoded_outcome(tool, ["polish"]) == (
        "ok",
        "---\nname: polish\ndescription: tidy prose\n---\nbody\n",
    )
    suite = {"skill": tool}
    assert required_parameters("skill", suite) == ["name"]
    assert recorded_arguments("skill", {}, suite) == []
