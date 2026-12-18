# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A scripted Claude harness stream, as JSON lines, and the texts it carries, for parser tests."""

from __future__ import annotations

import json
from typing import Any

THINKING = "The user wants a file. Write it, then list the directory."
INTERIM = "Creating a.txt now."
FINAL = "Created a.txt and listed the directory."


def assistant_line(*parts: dict[str, Any]) -> str:
    return json.dumps({"type": "assistant", "message": {"content": list(parts)}})


CLAUDE_LINES = [
    json.dumps({"type": "system", "subtype": "init"}),
    assistant_line({"type": "thinking", "thinking": THINKING, "signature": "sig"}),
    assistant_line({"type": "text", "text": INTERIM}),
    assistant_line(
        {"type": "tool_use", "id": "toolu_1", "name": "Bash", "input": {"command": "ls"}}
    ),
    json.dumps(
        {
            "type": "user",
            "message": {
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": "toolu_1",
                        "content": "a.txt",
                        "is_error": False,
                    }
                ]
            },
        }
    ),
    json.dumps(
        {
            "type": "result",
            "subtype": "success",
            "is_error": False,
            "result": FINAL,
            "usage": {"input_tokens": 5, "output_tokens": 9},
        }
    ),
]
