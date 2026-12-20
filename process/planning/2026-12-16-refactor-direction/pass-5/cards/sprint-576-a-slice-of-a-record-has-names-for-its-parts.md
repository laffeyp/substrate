---
id: 576
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 576 — a slice of a record has names for its parts

*Committed in substrate-ui.*

## scope

`extract_context_slice` in `topologies/session/session_records/context_slice.py` gives a `ContextSlice`, a named tuple of the four values it gave. Choosing the events, and cutting the slice to its size, are two steps, and the slice of one event too large for the cap is a function. Every text and every count is today's.

## prerequisites

- 385 (leaves the imports of the module)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_records/context_slice.py`, as card 385 leaves it
- `topologies/session/prompt_assembly/fragments.py` and `topologies/session/child_session_delegation/delegate_tool.py`, its callers
- `tests/orchestration/delegation/test_delegate_context_slice.py`, `tests/orchestration/prompts/test_prompt_fragment_parent_context.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The callers unpack four values, in the order they have, and do not change.
- A later event that fits is kept after one that does not.
- The counts of bytes are those of the blocks, without the line breaks between them.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_records/context_slice.py`
- `tests/orchestration/delegation/test_delegate_context_slice.py`, one test more

### Edits

1. **`context_slice.py`**, the function `extract_context_slice`. New, in its place:

```python
class ContextSlice(NamedTuple):
    text: str = ""
    elided_count: int = 0
    elided_bytes: int = 0
    is_one_event_cut: bool = False


def _size(block: str) -> int:
    return len(block.encode("utf-8"))


def _slice_of_one_large_event(block: str, others: list[str], cap_bytes: int) -> ContextSlice:
    others_bytes = sum(_size(other) for other in others)
    left_out = (
        f"{len(others)} more matching events elided ({others_bytes} bytes)"
        if others
        else "no other events fit"
    )
    note = (
        f"\n... this single event is {_size(block)} bytes, larger than the "
        f"{cap_bytes}-byte slice cap; {left_out}"
    )
    return ContextSlice(block + note, len(others), others_bytes, is_one_event_cut=True)


def _slice_within(blocks: list[str], cap_bytes: int) -> ContextSlice:
    kept: list[str] = []
    elided: list[int] = []
    room = cap_bytes
    for block in blocks:
        if _size(block) <= room:
            kept.append(block)
            room -= _size(block)
        else:
            elided.append(_size(block))
    text = "\n".join(kept)
    if elided:
        text += f"\n... {len(elided)} events elided; narrow the range ({sum(elided)} bytes)"
    return ContextSlice(text, len(elided), sum(elided))


def extract_context_slice(
    record_root: Path,
    parent_seq_range: tuple[int, int],
    kinds: tuple[str, ...],
    cap_bytes: int,
) -> ContextSlice:
    first, last = parent_seq_range
    blocks = [
        format_context_event(event)
        for event in read_record(record_root, resolve_blobs=True)
        if first <= int(event.get("seq", -1)) <= last
        and (not kinds or slice_kind_matches(event, set(kinds)))
    ]
    if not blocks:
        return ContextSlice()
    if _size(blocks[0]) > cap_bytes:
        return _slice_of_one_large_event(blocks[0], blocks[1:], cap_bytes)
    return _slice_within(blocks, cap_bytes)
```

2. Its imports. Old:

```python
from typing import Any
```

New:

```python
from typing import Any, NamedTuple
```

3. `__all__`. Old:

```python
__all__ = [
    "extract_context_slice",
```

New:

```python
__all__ = [
    "ContextSlice",
    "extract_context_slice",
```

4. **`tests/orchestration/delegation/test_delegate_context_slice.py`**, at the end of the file:

```python


async def test_a_large_event_is_elided_and_a_later_small_one_is_kept(tmp_path: Path) -> None:
    class Said(Struct, frozen=True):
        text: str

    async def _say(_given: object) -> AsyncIterator[Said]:
        for text in ("a", "b" * 400, "c"):
            yield Said(text)

    say = Producer(_say, (Said,))
    await Topology(producers=(say,), initial=(Initial(say, {}),)).run(tmp_path)

    cut = extract_context_slice(tmp_path, (0, 2**31), ("Said",), cap_bytes=200)
    one = extract_context_slice(tmp_path, (0, 2**31), ("Said",), cap_bytes=10)

    assert '"a"' in cut.text and '"c"' in cut.text and '"bbb' not in cut.text
    assert (cut.elided_count, cut.is_one_event_cut) == (1, False)
    assert cut.text.endswith(f"\n... 1 events elided; narrow the range ({cut.elided_bytes} bytes)")
    assert (one.elided_count, one.is_one_event_cut) == (2, True)
    assert "larger than the 10-byte slice cap; 2 more matching events elided" in one.text
```

and its imports. Old:

```python
from pathlib import Path
from typing import Any

import pytest

from topologies.session.session_records.context_slice import extract_context_slice
```

New:

```python
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

import pytest
from msgspec import Struct

from substrate import Initial, Producer, Topology
from topologies.session.session_records.context_slice import extract_context_slice
```

5. `uv run --project . ruff format` on the two files.

### Content assertions

- `git diff --exit-code HEAD -- topologies/session/prompt_assembly topologies/session/child_session_delegation`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_records/context_slice.py tests/orchestration/delegation/test_delegate_context_slice.py` returns 0
- `uv run --project . ruff format --check topologies/session/session_records/context_slice.py tests/orchestration/delegation/test_delegate_context_slice.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/session_records/context_slice.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_records/context_slice.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/delegation/test_delegate_context_slice.py tests/orchestration/prompts/test_prompt_fragment_parent_context.py tests/orchestration/session/test_session_producers.py tests/test_server_session_turn_context.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The tests of the two callers read the text of a slice, its counts and the note on an event that is too large.

## rules

- 14: choosing, cutting and wording are separate steps.
- 16: the four values have names.

## done criteria

No function of the module holds both the read of the record and the words of a note.

## notes

The old loop asked of each event whether nothing was kept and it was too large. That is true of the first event alone: a first event that fits is kept.

`session-prompts-and-drivers` has the two callers. They may read the parts by name; nothing asks them to.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its test, one concept.
