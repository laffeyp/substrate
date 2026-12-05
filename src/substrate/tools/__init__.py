# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool abstraction a tool-using topology uses.

Expand-phase re-exports from `substrate.topologies.tool_loop.tools` and
`substrate.topologies.tool_loop.background`. The definitions still live in those
modules today; this package is the new public import path that callers migrate to one
file at a time (Strangler Fig). The contract phase moves the definitions here and the
old modules become empty or thin re-exports in the other direction.

Design: `RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md:572-574` names the
cause ("`session/vocabulary.py` imports tool-name constants from `tool_loop.tools`,
while `tool_loop` is supposed to sit below `session`") and its cure ("Tool identity
moves into `tools/`, which knows nothing of sessions"). r4:931 places `tools/` at the
top level. Design paper for Layout B of the session topology/service split:
`process/planning/2026-12-05-session-split-and-refactor-process-research/PAPER-2026-12-05-session-topology-service-split-r1.md`.
"""

from __future__ import annotations

from ..topologies.tool_loop.tools import (
    CALCULATOR,
    TOOL_NAME_ADD,
    TOOL_NAME_BASH,
    TOOL_NAME_BASH_OUTPUT,
    TOOL_NAME_BASH_STOP,
    TOOL_NAME_BASH_TASKS,
    TOOL_NAME_BUILD,
    TOOL_NAME_DELEGATE,
    TOOL_NAME_EDIT_FILE,
    TOOL_NAME_FETCH_URL_IMAGE,
    TOOL_NAME_GLOB,
    TOOL_NAME_GREP,
    TOOL_NAME_INSPECT_RECORD,
    TOOL_NAME_LIST_APPLICATIONS,
    TOOL_NAME_LIST_DIR,
    TOOL_NAME_LIST_RECORDS,
    TOOL_NAME_LIST_SESSIONS,
    TOOL_NAME_LIST_TOPOLOGIES,
    TOOL_NAME_MUL,
    TOOL_NAME_READ_FILE,
    TOOL_NAME_READ_IMAGE,
    TOOL_NAME_REVIEW,
    TOOL_NAME_RUN,
    TOOL_NAME_RUN_TOPOLOGY,
    TOOL_NAME_RUN_TOPOLOGY_POLL,
    TOOL_NAME_WEB_FETCH,
    TOOL_NAME_WRITE_FILE,
    TOOL_NAMES,
    Add,
    Bash,
    BashOutput,
    BashStop,
    BashTasks,
    EditFile,
    FetchUrlImage,
    Glob,
    Grep,
    ListDir,
    Mul,
    ReadFile,
    ReadImage,
    Tool,
    ToolCancelled,
    ToolContext,
    WebFetch,
    WriteFile,
    args_schema,
    decode_args,
    full_suite,
    kill_process_group,
    ollama_tools,
    parse_tool_call,
    positive_int,
    required_params,
    suite_describe,
)

__all__ = [
    # abstraction
    "Tool",
    "ToolContext",
    "ToolCancelled",
    # per-tool arg Structs
    "ReadFile",
    "ReadImage",
    "FetchUrlImage",
    "ListDir",
    "Glob",
    "Grep",
    "Add",
    "Mul",
    "WebFetch",
    "EditFile",
    "WriteFile",
    "Bash",
    "BashOutput",
    "BashStop",
    "BashTasks",
    # suite builders and describers
    "full_suite",
    "suite_describe",
    "args_schema",
    "decode_args",
    "ollama_tools",
    "parse_tool_call",
    "required_params",
    "CALCULATOR",
    # shared helpers
    "positive_int",
    "kill_process_group",
    # tool-name constants (closed set; TOOL_NAMES frozenset carries the enum)
    "TOOL_NAMES",
    "TOOL_NAME_ADD",
    "TOOL_NAME_MUL",
    "TOOL_NAME_READ_FILE",
    "TOOL_NAME_READ_IMAGE",
    "TOOL_NAME_FETCH_URL_IMAGE",
    "TOOL_NAME_LIST_DIR",
    "TOOL_NAME_GLOB",
    "TOOL_NAME_GREP",
    "TOOL_NAME_WEB_FETCH",
    "TOOL_NAME_EDIT_FILE",
    "TOOL_NAME_WRITE_FILE",
    "TOOL_NAME_BASH",
    "TOOL_NAME_BASH_OUTPUT",
    "TOOL_NAME_BASH_STOP",
    "TOOL_NAME_BASH_TASKS",
    "TOOL_NAME_DELEGATE",
    "TOOL_NAME_RUN",
    "TOOL_NAME_REVIEW",
    "TOOL_NAME_BUILD",
    "TOOL_NAME_INSPECT_RECORD",
    "TOOL_NAME_LIST_RECORDS",
    "TOOL_NAME_LIST_SESSIONS",
    "TOOL_NAME_LIST_TOPOLOGIES",
    "TOOL_NAME_LIST_APPLICATIONS",
    "TOOL_NAME_RUN_TOPOLOGY",
    "TOOL_NAME_RUN_TOPOLOGY_POLL",
]
