# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey


from tests.support.tool_loop import SUITE


# ── native tool-calling parser: grounded in REAL local-model output shapes ────────────────────────
# The two shapes below were captured live (2026-07-01) from Ollama: llama3.2:1b returns a native
# `tool_calls` array; qwen2.5-coder:7b emits the SAME call as a bare JSON object in `content` with no
# `tool_calls`. The parser must handle BOTH or it silently fails on one model (finding-28). Testing
# against the recorded real shapes, not an invented one, is the point.


def test_parse_tool_call_handles_native_toolcalls_and_json_in_content():
    from substrate.agents.tools.tool_arguments import parse_tool_call

    expected = ("tool", ("write_file", ["/tmp/hi.txt", "hello world"]))

    # llama3.2:1b — native tool_calls, arguments as a dict.
    llama = {
        "content": "",
        "tool_calls": [
            {
                "function": {
                    "name": "write_file",
                    "arguments": {"path": "/tmp/hi.txt", "text": "hello world"},
                }
            }
        ],
    }
    assert parse_tool_call(llama, SUITE) == expected

    # qwen2.5-coder:7b — the SAME call as a JSON object in content, tool_calls absent.
    qwen = {
        "content": '{\n  "name": "write_file",\n  "arguments": {\n    "path": "/tmp/hi.txt",\n    "text": "hello world"\n  }\n}',
        "tool_calls": None,
    }
    assert parse_tool_call(qwen, SUITE) == expected

    # a ```json-fenced call in content is still recovered (outer braces delimit it).
    fenced = {
        "content": '```json\n{"name": "list_dir", "arguments": {"path": "/etc"}}\n```',
        "tool_calls": None,
    }
    assert parse_tool_call(fenced, SUITE) == ("tool", ("list_dir", ["/etc"]))

    # named args mapped to positional in schema order (path, search, replace).
    edit = {
        "content": "",
        "tool_calls": [
            {
                "function": {
                    "name": "edit_file",
                    "arguments": {"path": "f.py", "search": "a", "replace": "b"},
                }
            }
        ],
    }
    assert parse_tool_call(edit, SUITE) == ("tool", ("edit_file", ["f.py", "a", "b"]))

    # plain prose with no call -> a final answer, not a bogus tool.
    assert parse_tool_call({"content": "The result is 20.", "tool_calls": None}, SUITE) == (
        "answer",
        "The result is 20.",
    )
    # an unknown tool name is NOT treated as a call.
    assert parse_tool_call(
        {"content": '{"name": "rm_rf", "arguments": {"path": "/"}}', "tool_calls": None}, SUITE
    ) == ("answer", '{"name": "rm_rf", "arguments": {"path": "/"}}')

    # reproduce-then-kill (arena, qwen2.5-coder:7b, 2026-07-01): a model that BATCHES several tool
    # calls into one message emits concatenated objects. The old greedy first-{-to-last-} span was
    # invalid JSON -> the whole thing degraded to a no-op FinalAnswer and ZERO tools ran. The
    # first-balanced-object parse extracts the FIRST call; the loop runs it and the model continues.
    batched = {
        "content": (
            '{"name": "write_file", "arguments": {"path": "g.py", "text": "x"}}\n'
            '{"name": "grep", "arguments": {"regex": "x", "path": "g.py"}}'
        ),
        "tool_calls": None,
    }
    assert parse_tool_call(batched, SUITE) == ("tool", ("write_file", ["g.py", "x"]))
