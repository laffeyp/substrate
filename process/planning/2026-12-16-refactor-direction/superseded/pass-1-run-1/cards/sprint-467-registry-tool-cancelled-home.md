# Sprint 467 — the working agreement's registry names `ToolCancelled`'s new home

```yaml
---
id: 467
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (registry row). Written against substrate `fbddbee4`.

## scope

In the canonical home registry of `process/WORKING_AGREEMENT.md`, take `ToolCancelled` out of the row for `tool.py` (line 141) and add one row after it naming `substrate/tools/exceptions.py` as its home. The property to check: exactly one registry row names `ToolCancelled`, and that row names `substrate/tools/exceptions.py`.

## prerequisites

- 465 (`ToolCancelled` lives only in `substrate/tools/exceptions.py`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `process/WORKING_AGREEMENT.md` (413 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Line 141 changes and one line is inserted after it (414 lines after); no other line changes.

## artifact contract

### Files created

- none

### Files modified

- `process/WORKING_AGREEMENT.md`

### Steps

1. Replace line 141 with the two lines below. Line 140 (the relation measures' row) and line 142 (the tool-call argument helpers' row) stay.

   Old (line 141):

```markdown
| What a tool is to the loop (`Tool`, `ToolContext`, `ToolCancelled`) and the two argument helpers every body shares (`positive_integer`, `require_argument`), the library tools' name constants (`TOOL_NAME_READ_FILE` through `TOOL_NAME_INSPECT_RECORD`) and `LIBRARY_TOOL_NAMES`, `as_boolean` and `resolve_path` | `substrate/agents/tools/tool.py` | The fields of a tool (name, describe, deterministic, run, schema, args_type, workspace: the folder its relative paths resolve against), what the producer hands a body for one call, the interrupt a walking tool raises, the error text a model reads for a count below 1, and the error text for a missing required argument; writes no state (A3, A6, A9). Each argument Struct lives with the module that owns its body (A6). |
```

   New (lines 141–142):

```markdown
| What a tool is to the loop (`Tool`, `ToolContext`) and the two argument helpers every body shares (`positive_integer`, `require_argument`), the library tools' name constants (`TOOL_NAME_READ_FILE` through `TOOL_NAME_INSPECT_RECORD`) and `LIBRARY_TOOL_NAMES`, `as_boolean` and `resolve_path` | `substrate/agents/tools/tool.py` | The fields of a tool (name, describe, deterministic, run, schema, args_type, workspace: the folder its relative paths resolve against), what the producer hands a body for one call, the error text a model reads for a count below 1, and the error text for a missing required argument; writes no state (A3, A6, A9). Each argument Struct lives with the module that owns its body (A6). |
| `ToolCancelled` (the interrupt a walking tool raises) | `substrate/tools/exceptions.py` | The tools package's exceptions module; writes no state. |
```

### Content assertions

- `grep -c 'ToolCancelled' process/WORKING_AGREEMENT.md` prints `1`.
- `grep -c '^| `ToolCancelled` (the interrupt a walking tool raises) | `substrate/tools/exceptions.py` |' process/WORKING_AGREEMENT.md` prints `1`.
- `sed -n 141p process/WORKING_AGREEMENT.md | grep -c 'What a tool is to the loop (`Tool`, `ToolContext`) and'` prints `1`.
- `test "$(wc -l < process/WORKING_AGREEMENT.md | tr -d ' ')" = 414` returns 0.

- Before the commit, `git diff --numstat -- process/WORKING_AGREEMENT.md` prints `2`, a tab, `1`, a tab, `process/WORKING_AGREEMENT.md`.

### Command exit codes

- `sh -c "test \"\$(grep -c 'substrate/tools/exceptions.py' process/WORKING_AGREEMENT.md)\" = 1"` returns 0.

No `ruff`, `mypy` or `pytest` command: the card changes no Python file (chunk 1 deck, "Edited under direction 25").

## observation contract

- Not behavior-touching: a registry row is read by people and agents, not by code. Nothing to observe.

## done criteria

The registry gives `ToolCancelled` one home, `substrate/tools/exceptions.py`, and the content assertions hold.

## notes

- Hard rule 7: the registry names the file that owns each type, so a move updates it.
- The row keeps `substrate/agents/tools/tool.py` as it stands: the paths of rows 141–152 and 206 predate the move of `agents/tools/` to `tools/`, and correcting them is outside this pass's concerns (deck, "Left outside the cards"). The new row names the real path.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; no observation contract needed.
- [x] Sprint sweet spot honored: 1 file, one concept.
