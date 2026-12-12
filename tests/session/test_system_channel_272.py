# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""K272: the system channel (session vocabulary § P.3).

A bundle's style goes on the driver's system channel. A driver with one (`system_channel = True`)
receives it as `system=`; any other receives it ahead of the prompt with a blank line between.
Either way `PromptComposed.system` and `.text` are what the driver read.
"""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

import pytest

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.agents.command_line.responder import CommandLineResponder
from substrate.agents.ollama.responder import OllamaResponder
from substrate.agents.model_call import ModelRequest
from substrate.agents.testing.responders import channel_respond_to
from substrate.agents.testing.responders import plain_respond_to
from substrate.session import UserMessage, session_topology
from substrate.session.transcript import head_block
from tests.support.session_build import session_config

STYLE = "STYLE-TEXT"
METHOD = "METHOD-TEXT"


class Plain:
    """No system channel: records every prompt. The scripting method is private (`_reply`) so the
    merged `respond(request)` seam, supplied by the shared `plain_respond_to`, does not collide with
    it; `plain_respond_to` folds the system text into the prompt and calls `_reply`."""

    name = "plain"
    respond = plain_respond_to

    def __init__(self) -> None:
        self.calls: list[str] = []

    def _reply(self, prompt: str) -> str:
        self.calls.append(prompt)
        return "done"


class Channel:
    """A system channel: records every (system, prompt) pair."""

    name = "channel"
    system_channel = True
    respond = channel_respond_to

    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    async def arespond(self, prompt: str, *, system: str = "") -> str:
        self.calls.append((system, prompt))
        return "done"


def _bundle(home: Path) -> None:
    b = home / "bundles" / "styled"
    b.mkdir(parents=True)
    (b / "bundle.toml").write_text('[bundle]\nname = "styled"\n', encoding="utf-8")
    (b / "style.md").write_text(STYLE, encoding="utf-8")
    (b / "methodology.md").write_text(METHOD, encoding="utf-8")


def _run(root: Path, driver: Any) -> list[dict[str, Any]]:
    um = UserMessage(text="HELLO", turn_index=0, assembled_prompt="", slash_source="chat")
    topo = session_topology(
        config=session_config(
            driver=driver,
            driver_name="d",
            driver_context_tokens=100_000,
            tools={},
            session_id="s_272",
            workspace_path=str(root.parent),
            bundle="styled",
            first_turn_user_message=um,
        )
    )
    asyncio.run(Runtime(root).run(topo, name="session"))
    return [
        e["payload"] for e in read_record(root, resolve_blobs=True) if e["kind"] == "PromptComposed"
    ]


def test_head_block_puts_style_in_the_system_part() -> None:
    fragments = [
        (1, {"source": "bundle_style", "text": STYLE, "precedence": 3}),
        (2, {"source": "bundle_methodology", "text": METHOD, "precedence": 5}),
        (3, {"source": "bundle_personality", "text": "OLD-STYLE", "precedence": 3}),
    ]
    system, head, _reminder, seqs = head_block("SEED", fragments)
    assert system == f"{STYLE}\n\nOLD-STYLE"
    assert head == f"SEED\n\n{METHOD}"
    assert seqs == (1, 2, 3)


def test_a_driver_with_a_channel_gets_the_style_as_system(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("SUBSTRATE_HOME", str(tmp_path / "home"))
    _bundle(tmp_path / "home")
    driver = Channel()
    (composed,) = _run(tmp_path / "record", driver)
    assert driver.calls == [(composed["system"], composed["text"])]
    assert composed["system"] == STYLE
    assert STYLE not in composed["text"] and METHOD in composed["text"]


def test_a_driver_without_one_gets_system_then_a_blank_line_then_the_prompt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("SUBSTRATE_HOME", str(tmp_path / "home"))
    _bundle(tmp_path / "home")
    driver = Plain()
    (composed,) = _run(tmp_path / "record", driver)
    assert driver.calls == [f"{composed['system']}\n\n{composed['text']}"]


def test_no_system_text_leaves_the_prompt_alone() -> None:
    driver = Plain()
    asyncio.run(driver.respond(ModelRequest(prompt="P")))
    assert driver.calls == ["P"]


def test_cli_call_with_and_without_a_flag() -> None:
    # K348: the prompt goes on standard input; the command line holds the system text's flag.
    flagged = CommandLineResponder(["claude", "-p"], system_flag=["--system-prompt"])
    assert flagged.system_channel
    assert flagged._call("P", "S") == (["claude", "-p", "--system-prompt", "S"], "P")
    assert flagged._call("P", "") == (["claude", "-p", "--system-prompt", ""], "P")
    assert flagged.at("/tmp")._call("P", "S") == (["claude", "-p", "--system-prompt", "S"], "P")
    bare = CommandLineResponder(["codex", "exec"])
    assert not bare.system_channel
    assert bare._call("P", "S") == (["codex", "exec"], "S\n\nP")


def test_ollama_sends_the_call_system_as_a_system_message() -> None:
    r = OllamaResponder("m", system="FALLBACK")
    _h, payload = r._request("P", system="S")
    assert payload["messages"] == [
        {"role": "system", "content": "S"},
        {"role": "user", "content": "P"},
    ]
    _h, payload = r._request("P")
    assert payload["messages"][0] == {"role": "system", "content": "FALLBACK"}


def test_cache_layout_moves_the_session_stable_texts_to_system() -> None:
    """UI sprint 121 (§ P.3): the opt-in layout puts role, methodology and the tool list on the
    system channel too; the default leaves them in the user turn."""
    from substrate.session.vocabulary import CACHE_LAYOUT_SOURCES, SYSTEM_SOURCES

    fragments = [
        (1, {"source": "bundle_style", "text": STYLE, "precedence": 3}),
        (2, {"source": "role", "text": "ROLE", "precedence": 0}),
        (3, {"source": "bundle_methodology", "text": METHOD, "precedence": 5}),
        (4, {"source": "tools_suite", "text": "TOOLS", "precedence": 20}),
    ]
    system, head, _r, _s = head_block("SEED", fragments)
    assert system == STYLE and head == f"SEED\n\nROLE\n\n{METHOD}\n\nTOOLS"
    on = frozenset(SYSTEM_SOURCES | CACHE_LAYOUT_SOURCES)
    system, head, _r, _s = head_block("SEED", fragments, on)
    assert system == f"ROLE\n\n{STYLE}\n\n{METHOD}\n\nTOOLS" and head == "SEED"
