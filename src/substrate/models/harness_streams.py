# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from typing import Final

SUBSTRATE_MCP_SERVER: Final[str] = "substrate"


def calls_substrate_mcp(tool: str) -> bool:
    return tool.startswith(
        (
            f"mcp__{SUBSTRATE_MCP_SERVER}__",
            f"{SUBSTRATE_MCP_SERVER}.",
            f"{SUBSTRATE_MCP_SERVER}-",
        )
    )
