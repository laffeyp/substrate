---
id: 394
status: pending
phase: 5
pass_kind: docs
---

# Sprint 394 — the agreement says where the tool events live

## scope

Two rows of the canonical home registry in `WORKING_AGREEMENT.md` say what `topologies/session/events.py` and `topologies/session/producers/lifecycle.py` now hold.

## prerequisites

- 388, 393 (make the change the rows describe)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Canonical home registry"
- `topologies/session/events.py`, as card 393 leaves it
- `topologies/session/producers/lifecycle.py`, as card 388 leaves it

## signal contract

### Emits

- none; a document

### Consumes

- the files under `context_files`

### Invariants

- No other row changes.

## artifact contract

### Files created

- none

### Files modified

- `WORKING_AGREEMENT.md`

### Edits

Each text below stands once in the file. The rest of its row stays.

Line 286, the row of the events. Old:

```
`InterruptRequested`, `FileWritten`, `SessionChanged`, the harness call Structs and the rest;
```

New:

```
`InterruptRequested`, `FileWritten`, `SessionChanged`, `ToolCall`, `ToolResult`, `ToolProgress`, `FinalAnswer`, the harness call Structs and the rest; who asked for a tool, `ToolCallOrigin`;
```

Line 304, the row of the small Producers. Old:

```
and the tool step with its MCP delivery, `session_tool_factory` and `tool_state_factory` |
```

New:

```
and the tool step with its MCP delivery, `session_tool_factory` |
```

In the same row. Old:

```
(`SessionStarted`, the first `UserMessage`, `Returned`, `SessionEnded`, `ToolResult`) and that an MCP call's result is handed back to the waiting channel.
```

New:

```
(`SessionStarted`, the first `UserMessage`, `Returned`, `SessionEnded`, `ToolProgress`, `ToolResult`), that one `ToolRunner` of `substrate_tools` runs the tools of a run, and that an MCP call's result is handed back to the waiting channel.
```

### Content assertions

- `grep -q 'who asked for a tool, .ToolCallOrigin.;' WORKING_AGREEMENT.md`
- `grep -q 'one .ToolRunner. of .substrate_tools. runs the tools of a run' WORKING_AGREEMENT.md`
- `sh -c '! grep -n "tool_state_factory" WORKING_AGREEMENT.md'`

### Command exit codes

- `uv run --project . python scripts/check_server_refs.py` returns 0

## observation contract

None; a document.

## rules

None of rules 11 to 21 speaks to this file. The registry is the kit's hard rule 7.

## done criteria

The two rows name what their modules hold.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
