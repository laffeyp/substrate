---
id: 228
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 228 — the code review and the tool loop use the new View and Predicate

## scope

`topologies/code_review/topology.py` and `topologies/tool_loop/topology.py` declare their View with `kind_buffer` and give their Triggers a `Predicate`. Neither names a projection class or an old module path.

## prerequisites

- 061, 131 (create `producer/producer.py` and `topology/topology.py`)
- 064, 071 (the View and `kind_buffer`)
- 067, 073 (the Predicate and the Trigger that takes it)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topologies/code_review/topology.py`
- `src/substrate/topologies/tool_loop/topology.py`
- `src/substrate/topologies/tool_loop/events.py`
- `src/substrate/topology/join.py`
- `src/substrate/view/standard.py`
- `src/substrate/predicate/predicate.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The names of the Views, the ids of the Triggers and the recorded inputs do not change, and neither does a committed record.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/code_review/topology.py`
- `src/substrate/topologies/tool_loop/topology.py`

### Edits

**`src/substrate/topologies/code_review/topology.py`**, lines 14–47. Old:

```python
from substrate.trigger import Once
from substrate.termination.recipes import all_completed, any_of, cancel_all_others
from substrate.termination.policy import quiescence
from substrate.view.standard import KindBuffer
from ...models.model_call import Responder, ModelRequest, ModelUsage
from ...topology.definition import Initial, Topology
from ...producer.definition import Producer
from ...trigger import Trigger
from ...view.definition import View, ViewName
from ...predicate.definition import completed
from ...topology.join import Join

_Body = Callable[[Any], AsyncIterator[Any]]

DEFAULT_ROLES: tuple[str, ...] = ("security", "performance", "style", "correctness", "clarity")


class _Vocab(StrEnum):
    CRITIQUES = "critiques"
    ADJUDICATE = "adjudicate"


CRITIQUES: View[tuple[dict[str, Any], ...]] = View(
    ViewName(_Vocab.CRITIQUES.value),
    lambda: KindBuffer("CritiquePosted"),
    lambda raw: tuple(raw),
)


class CritiquePosted(Struct, frozen=True):
    role: str
    severity: int
    summary: str
    line_refs: tuple[int, ...] = ()
```

New:

```python
from ...models.model_call import ModelRequest, ModelUsage, Responder
from ...predicate.predicate import Predicate, completed
from ...producer.producer import Producer
from ...termination.policy import quiescence
from ...termination.recipes import all_completed, any_of, cancel_all_others
from ...topology.join import Join
from ...topology.topology import Initial, Topology
from ...trigger import Once, Trigger
from ...view.standard import kind_buffer

_Body = Callable[[Any], AsyncIterator[Any]]

DEFAULT_ROLES: tuple[str, ...] = ("security", "performance", "style", "correctness", "clarity")


class _Vocab(StrEnum):
    CRITIQUES = "critiques"
    ADJUDICATE = "adjudicate"


class CritiquePosted(Struct, frozen=True):
    role: str
    severity: int
    summary: str
    line_refs: tuple[int, ...] = ()


CRITIQUES = kind_buffer(CritiquePosted, _Vocab.CRITIQUES)
```

**`src/substrate/topologies/code_review/topology.py`**, line 142 before the edit above. Old:

```python
        when=critiques_in.ready,
```

New:

```python
        when=Predicate(critiques_in.ready),
```

**`src/substrate/topologies/tool_loop/topology.py`**, lines 21–32. Old:

```python
from substrate.topologies.tool_loop.events import FinalAnswer, ToolCall, ToolResult
from substrate.topologies.tool_loop.model_step import ModelStep
from substrate.topologies.tool_loop.tool_runner import tool_runner
from substrate.tools.tool import Tool
from substrate.producer.definition import Producer
from substrate.termination.policy import quiescence
from substrate.topology.definition import Initial, Topology
from substrate.trigger.context import Ctx
from substrate.trigger import PerEvent, Trigger
from substrate.view.definition import View, ViewName
from substrate.termination.recipes import any_of, threshold_count
from substrate.view.standard import KindBuffer
```

New:

```python
from substrate.predicate.predicate import Predicate
from substrate.producer.producer import Producer
from substrate.termination.policy import quiescence
from substrate.termination.recipes import any_of, threshold_count
from substrate.tools.tool import Tool
from substrate.topologies.tool_loop.events import FinalAnswer, ToolCall, ToolResult
from substrate.topologies.tool_loop.model_step import ModelStep
from substrate.topologies.tool_loop.tool_runner import tool_runner
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Ctx, PerEvent, Trigger
from substrate.view.standard import kind_buffer
```

**`src/substrate/topologies/tool_loop/topology.py`**, lines 71–75 before the edit above. Old:

```python
    results_view: View[list[dict[str, Any]]] = View(
        ViewName(_Vocab.RESULTS.value),
        lambda: KindBuffer("ToolResult"),
        lambda raw: list(raw),
    )
```

New:

```python
    results_view = kind_buffer(ToolResult, _Vocab.RESULTS)
```

**`src/substrate/topologies/tool_loop/topology.py`**, line 101 before the edits above. Old:

```python
        when=within_budget,
```

New:

```python
        when=Predicate(within_budget),
```

**`src/substrate/topologies/tool_loop/topology.py`**, line 109 before the edits above. Old:

```python
        when=at_budget,
```

New:

```python
        when=Predicate(at_budget),
```

### Content assertions

- `sh -c '! grep -nE "KindBuffer|\.definition" src/substrate/topologies/code_review/topology.py src/substrate/topologies/tool_loop/topology.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/code_review/topology.py src/substrate/topologies/tool_loop/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/code_review/topology.py src/substrate/topologies/tool_loop/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topologies/code_review tests/topologies/tool_loop tests/examples tests/test_structure.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None beyond the tests and the records.

## rules

- 12: `kind_buffer` is the View each module made by hand.
- 16: a View's value is a tuple of the event's own type.

## done criteria

Both topologies use the new forms, and no record changes.

## notes

**The recorded inputs are the same.** The judge's `critiques` and the model step's `results` are recorded in their canonical form, where a `CritiquePosted` or a `ToolResult` is the payload it was recorded with. Each body still receives the copy decoded from the record, so `c["role"]` and the model step's reading of results do not change.

`kind_buffer` decodes every result at each read, where the old View copied the list. The loop reads it once for each step.

The three Triggers that take a `Predicate` have pinned names, so no id takes a Predicate's name.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
