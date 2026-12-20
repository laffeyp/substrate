---
id: 514
status: pending
phase: 5
pass_kind: docs
---

# Sprint 514 — the prompt and its window tell no history

*Committed in substrate-ui.*

## scope

The docstrings of `prompt_assembly/model_prompt.py` and `prompt_assembly/history_window.py` say what each module does, without the cards that built it. `attachment_lines` names the type of what it is given.

## prerequisites

- 384, 407 (change the imports of the two modules)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/prompt_assembly/model_prompt.py`, `history_window.py`
- `tests/orchestration/session/test_attachments.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No line of a body changes but the signature of `attachment_lines`.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/prompt_assembly/model_prompt.py`
- `topologies/session/prompt_assembly/history_window.py`

### Edits

1. **`topologies/session/prompt_assembly/model_prompt.py`**, lines 3–9. Old:

```python
"""One model call's prompt (session prompt builder, piece A; rebuilt in K261).

`compose_model_prompt` builds the whole prompt for one model call: the seed, the session's prompt
fragments and per_turn by precedence, the kept turns with the current one last, any interrupt,
background-task notices. The model step appends its pre-K261 endings, records the final text as
`PromptComposed` and sends it unchanged.
"""
```

New:

```python
"""The prompt of one model call, built from the seed, the fragments, the turns and the notices.

`compose_model_prompt` gives the text of the system channel and the prompt: the seed and the
fragments by their precedence, the turns that are kept, the current one last, then the notices of
work that ended. The model step adds the directive a call needs, records the text as
`PromptComposed` and sends that text.
"""
```

Line 13. Old:

```python
from collections.abc import Mapping
```

New:

```python
from collections.abc import Iterable, Mapping
```

Line 118. Old:

```python
def attachment_lines(attachments: Any) -> list[str]:
```

New:

```python
def attachment_lines(attachments: Iterable[object] | None) -> list[str]:
```

2. **`topologies/session/prompt_assembly/history_window.py`**, lines 3–9. Old:

```python
"""The history window (rebuilt in K261): which turns and tool outputs fit the budget.

The window keeps the most recent turns whose rendered size fits the budget (driver context x
headroom, minus the fixed head); the current turn always stays. When turns drop, one
`TranscriptCompacted` names the dropped range. Sizes are token counts (`token_count`, § AG, K352);
the driver's own counts for each call are on `ModelReply.usage` (K262).
"""
```

New:

```python
"""Plans which turns and which tool outputs of a session fit the budget of the next prompt.

The budget is the model's context window times a headroom, less the head of the prompt. The outputs
of old tool calls are cleared first; if the rest is still too large, the oldest turns are dropped.
The current turn always stays. Sizes are counts of tokens, corrected by what the model reports.
"""
```

### Content assertions

- `sh -c '! grep -nE "K[0-9]{3}|§|piece A" topologies/session/prompt_assembly/model_prompt.py topologies/session/prompt_assembly/history_window.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/prompt_assembly` returns 0
- `uv run --project . ruff format --check topologies/session/prompt_assembly` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904 topologies/session/prompt_assembly/model_prompt.py topologies/session/prompt_assembly/history_window.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/prompt_assembly/model_prompt.py topologies/session/prompt_assembly/history_window.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_attachments.py tests/orchestration/prompts/test_prompt_window.py tests/orchestration/prompts/test_compaction_clearing.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 8: a docstring says what the module does.
- 16: `attachment_lines` takes what a recorded message holds, a list or nothing, and looks at each entry.

## done criteria

Neither module breaks a code of the standard.

## notes

The bodies wait for row 518 of the deck. `event_lines`, a chain of tests on the kind, stays in the complexity baseline until then.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
