# Sprint 339 — finish `scripts/run_tool_agent.py`

---
id: 339
status: pending
phase: 1
pass_kind: architecture
---

## scope

`scripts/run_tool_agent.py` imports `RunStatus` from `substrate.runtime.run_result`, the module that defines it, and opens with one sentence saying what the script does, with its usage below and no section mark.

## prerequisites

- 013 (defines `RunStatus` in `src/substrate/runtime/run_result.py`)

## context_files

- `scripts/run_tool_agent.py`
- `tests/scripts/test_run_tool_agent.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `scripts/run_tool_agent.py`

### Invariants

- The command-line options and the printed output do not change.

## artifact contract

### Files created

- none

### Files modified

- `scripts/run_tool_agent.py`

### Edits

Lines 3–19, old:

```python
"""Run the tool-loop agent: a real local Ollama model driving substrate's tool loop.

The runnable entrypoint for `docs/tool-loop/tool-loop-agent.md`. Give it a task and a model; it runs
the `tool_loop` topology in walkthrough mode with the real tool suite, then prints what the model
did (the ToolCalls / ToolResults / FinalAnswer) and where the full replayable record landed.

Examples:
    cd substrate
    uv run python scripts/run_tool_agent.py \
        --task "Create a file at {workdir}/out.txt containing exactly: substrate works. Then
        answer."
    uv run python scripts/run_tool_agent.py --model llama3.2:1b --read-only \
        --task "List the .py files under {workdir} and tell me how many there are."

SAFETY: without --read-only the suite includes edit_file / write_file / bash, which mutate the host
and are UNGATED (see docs/tool-loop/tool-loop-agent.md §5). Point --workdir at a scratch directory.
"""
```

New:

```python
"""Runs the tool-loop topology with a local Ollama model and prints what the model did.

Usage, with Ollama running and the model pulled:
    uv run python scripts/run_tool_agent.py --task "Write the word hello to {workdir}/out.txt."
    uv run python scripts/run_tool_agent.py --read-only --task "List the files in {workdir}."

--task        the task in plain English; {workdir} becomes the working folder (required)
--model       an Ollama model (default qwen2.5-coder:7b)
--workdir     the folder the agent works in (default a new temporary folder)
--max-steps   the most tool calls (default 6)
--max-tokens  the most tokens per model call (default 0: 32768 for a local model, no limit for an
              Ollama cloud model)
--read-only   leaves out the tools that edit, write and run commands
--think       turns on the model's thinking mode
--timeout     seconds allowed per model call (default 300)

Without --read-only the tools edit files and run shell commands on this machine, and nothing asks
first, so --workdir should name a scratch folder. The run record is written to <workdir>/record.
docs/tool-loop/tool-loop-agent.md is the guide.
"""
```

Lines 28–31, old:

```python
from substrate.models.ollama.responder import OllamaResponder
from substrate._support.kinds import RunStatus
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
```

New:

```python
from substrate.models.ollama.responder import OllamaResponder
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.runtime.run_result import RunStatus
```

### Content assertions

- `grep -qxF '"""Runs the tool-loop topology with a local Ollama model and prints what the model did.' scripts/run_tool_agent.py` returns 0
- `grep -qxF '    uv run python scripts/run_tool_agent.py --read-only --task "List the files in {workdir}."' scripts/run_tool_agent.py` returns 0
- `grep -qxF 'from substrate.runtime.run_result import RunStatus' scripts/run_tool_agent.py` returns 0
- `sh -c '! grep -q "_support" scripts/run_tool_agent.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/run_tool_agent.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/run_tool_agent.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml scripts/run_tool_agent.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/scripts/test_run_tool_agent.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The script names no `_support` module, opens with its sentence, and its test passes.

## notes

`tests/scripts/test_run_tool_agent.py` loads the script as a module, so it runs every import. The options and default values in the new text are those of `main`, lines 95–124 of the file before this card. What `--max-tokens 0` does comes from `src/substrate/models/ollama/responder.py`, lines 54–59: the limit is `num_ctx`, 32768, unless the model is an Ollama cloud model, which gets none. The help string at line 108, "0 = no cap (default)", is wrong for a local model; it is program output, so this card leaves it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
