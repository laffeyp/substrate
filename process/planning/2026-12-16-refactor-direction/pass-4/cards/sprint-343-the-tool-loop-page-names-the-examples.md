---
id: 343
status: pending
phase: 4
pass_kind: docs
---

# Sprint 343 — the page on the tool loop's future names the examples and forms that exist

## scope

`docs/tool-loop/tool-loop-futures.md` names the examples `tool_loop`, `pipeline`, `code_synthesis` and `recursive_decomposition`, and their records, where it named the reference topologies by number and the old walkthrough records.

## prerequisites

- 199, 230, 237 (the records the page names)
- 177 (recursive decomposition)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `docs/tool-loop/tool-loop-futures.md`
- `src/substrate/topologies/tool_loop/topology.py` and `model_step.py`
- `src/substrate/models/command_line/responder.py`

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- The two programs on the page, and what it calls a sketch, do not change.

## artifact contract

### Files created

- none

### Files modified

- `docs/tool-loop/tool-loop-futures.md`

### Edits

Line numbers are those of the file at `2a33cd0b`.

**`docs/tool-loop/tool-loop-futures.md`**, lines 3–5. Old:

```markdown
The `tool_loop` topology (`src/substrate/topologies/tool_loop/`) is the classic agent loop —
a model that calls tools, reads results, and calls again until it answers — expressed as a
Substrate topology. It ships, with a committed CI record (`substrate tail examples/tool_loop/records/ci_mode.record`).
```

New:

```markdown
The `tool_loop` topology (`src/substrate/topologies/tool_loop/`) is the classic agent loop —
a model that calls tools, reads results, and calls again until it answers — expressed as a
Substrate topology. The example `examples/tool_loop/` runs it with a calculator:
`python -m examples.tool_loop`, and `--model` for a live model. Its committed record is read with
`substrate tail examples/tool_loop/records/ci_mode.record`.
```

**`docs/tool-loop/tool-loop-futures.md`**, the end of the fourth paragraph. Old:

```markdown
surfacing as typed `ToolResult(ok=False, error=...)` observations rather than crashes — read the
module docstring. The patterns below build on that.
```

New:

```markdown
surfacing as typed `ToolResult(ok=False, error=...)` observations rather than crashes — read
[the guide to the tool loop](tool-loop-agent.md). The patterns below build on that.
```

**`docs/tool-loop/tool-loop-futures.md`**, the status line of section 2. Old:

```markdown
**Status: sketch. Mechanism: `pause_await_input` (the R-2 reference topology already does this).**
```

New:

```markdown
**Status: sketch. Mechanism: `pause_await_input`, which `examples/pipeline/` uses.**
```

**`docs/tool-loop/tool-loop-futures.md`**, the last paragraph of section 2. Old:

```markdown
This is the same mechanism R-2 uses to pause on `RetryExhausted` and resume on an operator
override — read `docs/walkthroughs/records/r2` to see a pause-and-resume on one continuous seq
sequence across a process boundary. The approval, the pause, and the resumed action are all on
the record: an auditable trail of who approved what, when, and what ran as a result.
```

New:

```markdown
This is the same mechanism the pipeline uses to pause on `RetryExhausted` and resume on an
operator's override. `examples/pipeline/records/ci_mode.record` shows a pause and a resumption on one
continuous seq sequence. `python -m examples.pipeline --root runs/pipeline` runs to the pause, and the
same command with `--override 2` resumes that record in a second process. The approval, the pause, and
the resumed action are all on the record: an auditable trail of who approved what, when, and what ran
as a result.
```

**`docs/tool-loop/tool-loop-futures.md`**, the last paragraph of section 3. Old:

```markdown
open-source model (`OllamaResponder`), or — via a `CliResponder` over a coding-agent CLI (Claude
Code, Codex, Gemini; see the CLI-backed-models research) — a *heterogeneous* agent whose model is
```

New:

```markdown
open-source model (`OllamaResponder`), or — via a `CommandLineResponder` over a coding-agent CLI
(Claude Code, Codex, Gemini) — a *heterogeneous* agent whose model is
```

**`docs/tool-loop/tool-loop-futures.md`**, the status line and the first paragraph of section 4. Old:

```markdown
**Status: sketch. Mechanism: embedded composition (R-3) or a recursive Trigger (recursive_decomposition).**

A tool does not have to be a leaf. A `delegate` tool can start a *sub-topology* — its own
tool-loop with its own model and tools — and return that sub-run's `FinalAnswer` as the
`ToolResult`. R-3 already runs an inner pipeline as an embedded substrate that exports only its
mapped result onto the outer run, with no inner kinds leaking across the boundary; a sub-agent is
that pattern with a tool-loop inside.
```

New:

```markdown
**Status: sketch. Mechanism: a Topology inside a Producer (`topology_producer`) or a recursive Trigger.**

A tool does not have to be a leaf. A `delegate` tool can start a *sub-topology* — its own
tool-loop with its own model and tools — and return that sub-run's `FinalAnswer` as the
`ToolResult`. `examples/code_synthesis/` already runs an inner topology inside a Producer and exports
only its result onto the outer run, with no inner kinds leaking across the boundary; a sub-agent is
that pattern with a tool-loop inside.
```

**`docs/tool-loop/tool-loop-futures.md`**, the second paragraph of section 4, its second line. Old:

```markdown
`recursive_decomposition`'s one-recursive-Trigger property: the spawn tree falls out of a single
```

New:

```markdown
the one recursive Trigger of `examples/recursive_decomposition/`: the spawn tree falls out of a single
```

**`docs/tool-loop/tool-loop-futures.md`**, section 7. Old:

```markdown
**Status: sketch. Mechanism: R-2's retry / escalate / pause patterns over `ToolResult(ok=False)`.**

Today a failed tool ends the loop with a reported failure. The richer behavior is R-2's
error-cascade applied to tool failures: a retry Trigger re-fires the tool with the failure reason
routed into its next input; escalate after N attempts to a different tool or a stronger model;
pause for a human (§2) when it cannot recover. These are not new primitives — they are R-2's
Triggers, Routes, and pause policy pointed at `ToolResult(ok=False)` instead of a transform fault.
```

New:

```markdown
**Status: sketch. Mechanism: the retry, the escalation and the pause of `examples/pipeline/`, over `ToolResult(ok=False)`.**

Today the model reads a failed call as a result and may try again, and three failures in a row end
the loop with a reported failure. The richer behavior is the pipeline's error cascade applied to tool
failures: a retry Trigger re-fires the tool with the failure reason routed into its next input;
escalate after N attempts to a different tool or a stronger model; pause for a human (§2) when it
cannot recover. These are not new primitives — they are the pipeline's Triggers, Route, and pause
policy pointed at `ToolResult(ok=False)` instead of a refused row.
```

### Content assertions

- `sh -c '! grep -nE "R-[123]\b|walkthroughs/records|CliResponder" docs/tool-loop/tool-loop-futures.md'`
- `sh -c 'for p in examples/tool_loop/records/ci_mode.record examples/pipeline/records/ci_mode.record examples/code_synthesis examples/recursive_decomposition docs/tool-loop/tool-loop-agent.md src/substrate/topologies/tool_loop; do test -e "$p" || exit 1; done'`
- `grep -q "_MAX_CONSECUTIVE_FAILS = 3" src/substrate/topologies/tool_loop/model_step.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/test_guides_import.py` returns 0

## observation contract

None; documentation.

## rules

- 16: the page points to the example that shows a mechanism.

## done criteria

Every example, record and class the page names exists.

## notes

Section 7 said that a failed tool ends the loop. `model_step` ends it after `_MAX_CONSECUTIVE_FAILS`, which is 3, and gives an earlier failure to the model.

Card 262 waits for this card.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
