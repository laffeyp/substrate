# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from typing import Final

# The name Substrate's MCP server goes by in a harness's config (kernel K284).
SUBSTRATE_MCP_SERVER: Final[str] = "substrate"


def calls_substrate_mcp(tool: str) -> bool:
    """Whether a tool name in a harness's stream is a call to Substrate's own MCP server: Claude
    Code names it `mcp__substrate__<tool>`, Codex `substrate.<tool>`, cursor-agent
    `substrate-<tool>`. Substrate records that call as its own `ToolCall` where it runs, so the stream's
    copy is not recorded again."""
    return tool.startswith(
        (
            f"mcp__{SUBSTRATE_MCP_SERVER}__",
            f"{SUBSTRATE_MCP_SERVER}.",
            f"{SUBSTRATE_MCP_SERVER}-",
        )
    )
