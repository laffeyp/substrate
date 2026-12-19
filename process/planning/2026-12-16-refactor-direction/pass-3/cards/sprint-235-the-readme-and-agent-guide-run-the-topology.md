---
id: 235
status: pending
phase: 3
pass_kind: docs
---

# Sprint 235 — the README and the agent guide run the Topology itself

## scope

`README.md` says that a Topology holds its parts and runs itself, no longer offers `TopologyBuilder`, and no longer counts `runtime/` in the core. The example in `docs/tool-loop/tool-loop-agent.md` runs its topology with `Topology.run`.

## prerequisites

- 142 to 146, 161 (leave `runtime/` with the deprecated forms and old paths)
- 148 (gives the Topology its `run`)
- 158 (marks the builder deprecated)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `README.md`
- `docs/tool-loop/tool-loop-agent.md`
- `tests/test_guides_import.py`

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- The example in the guide does what it did.

## artifact contract

### Files created

- none

### Files modified

- `README.md`
- `docs/tool-loop/tool-loop-agent.md`

### Edits

**`README.md`**, line 19. Old:

```
A **topology** is a typed declaration of which computations run and what connects them. A factory function returns that declaration; `TopologyBuilder` is an incremental way to construct the same object. One `Runtime` runs it. The declaration is built from the following ideas.
```

New:

```
A **topology** is a typed declaration of which computations run and what connects them. It is a class that extends `Topology`, or a `Topology` called with its parts. It holds every part, the Bus included, and runs itself: `await topology.run(record_root)`. The declaration is built from the following ideas.
```

**`README.md`**, line 130, in the middle of the line. Old:

```
Its primitives, `topology/`, `runtime/` and `record/` form the computation core;
```

New:

```
Its primitives, `topology/` and `record/` form the computation core; `runtime/` holds deprecated paths;
```

**`docs/tool-loop/tool-loop-agent.md`**, line 94. Old:

```python
from substrate import Runtime, read_record
```

New:

```python
from substrate import read_record
```

**`docs/tool-loop/tool-loop-agent.md`**, lines 115–122. Old:

```python
    result = await Runtime(record).run(
        tool_loop_topology(
            model_step=model_step(OllamaResponder("qwen2.5-coder:7b"), tools, task),
            tools=tools,
            deterministic=False,         # the tools touch the host, so a run cannot be repeated
            max_steps=6,
        )
    )
```

New:

```python
    agent = tool_loop_topology(
        model_step=model_step(OllamaResponder("qwen2.5-coder:7b"), tools, task),
        tools=tools,
        deterministic=False,             # the tools touch the host, so a run cannot be repeated
        max_steps=6,
    )
    result = await agent.run(record)
```

### Content assertions

- `sh -c '! grep -nE "TopologyBuilder|Runtime\(" README.md docs/tool-loop/tool-loop-agent.md'`
- `grep -qF 'holds deprecated paths;' README.md`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/test_guides_import.py` returns 0

## observation contract

None; the card changes no code.

## rules

- 17: the pages use the words of the code.

## done criteria

Neither page shows a deprecated way to declare or run a topology.

## notes

The rest of the agent guide names modules that earlier work removed (`substrate.adapters`, `CliResponder`, `full_suite`). This pass does not change what they describe, so the card leaves them; `DECK-callers.md` lists them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
