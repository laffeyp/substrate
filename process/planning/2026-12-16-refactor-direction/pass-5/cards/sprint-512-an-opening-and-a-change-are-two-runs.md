---
id: 512
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 512 — an opening and a change are two runs

*Committed in substrate-ui.*

## scope

In `prompt_assembly/session_prompt_producer.py` what the Producer writes when a session opens and what it writes when a setting changed are two functions, where one body asked at every step which run it was. The module leaves the complexity baseline, and its docstring tells no history.

## prerequisites

- 408 (changes the imports of the module)
- 510 (changes `scripts/complexity_baseline.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/prompt_assembly/session_prompt_producer.py`
- `topologies/session/triggers/inputs.py`, `change_input`
- `topologies/session/topology_definition.py`, the `Initial` of the Producer
- `tests/orchestration/prompts/test_continued_session_source.py`, `test_fragment_source_failure.py`, `test_changes_reach_next_prompt.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- An opening writes the seed warning, the fragments of each source in the order of the sources, then the continued conversation.
- A change writes a `SessionChanged` for each, then the fragments of the sources it names, each with its generation. A source that gives nothing writes one empty fragment, marked cleared.
- A source that raises writes one warning, and the next one runs.
- The body is `_session_prompt` inside `session_prompt_producer_factory`; the record names it.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/prompt_assembly/session_prompt_producer.py`
- `scripts/complexity_baseline.json`, two entries go

### Edits

1. **`topologies/session/prompt_assembly/session_prompt_producer.py`**, its docstring, lines 3–16. Old:

```python
"""The `session_prompt` producer (K263): which prompt sources run, in one step.

It runs once at session open and emits, in order:

1. `SessionWarning(kind=seed_alone_exceeds)` when the seed and `per_turn` alone pass the driver's
   headroom;
2. one or more `PromptFragment` per source the session names, built by `prompts/fragments.py`;
3. the events of a continued conversation, built by `prompts/continued_session.py`.

Before K263 each source was its own producer, so a failure stopped that source alone. Here each
source builds its fragments in full before any is yielded; a source that raises yields none, and
the producer records `SessionWarning(kind=fragment_source_failed, source_name=<source>,
detail=<the error>)` and goes on. The tool seam treats a tool's error the same way.
"""
```

New:

```python
"""The `session_prompt` Producer, which writes the fragments a session's prompts are built from.

When a session opens it writes a warning if the seed leaves no room, the fragments of each source
the session names, and the events of a conversation it continues. When a setting has changed it
writes the change and the fragments of the sources that the change rewrites.

A source builds all its fragments before one is written. One that raises writes none: a warning
names it and its error, and the others go on.
"""
```

Lines 20–24. Old:

```python
from collections.abc import AsyncIterator, Callable
from pathlib import Path
from typing import Any

from substrate import describe_error
```

New:

```python
from collections.abc import AsyncIterator, Callable, Iterator, Mapping
from pathlib import Path
from typing import Any

import msgspec

from substrate import describe_error
```

Lines 85–140, `session_prompt_producer_factory`. New:

```python
def _written_by(
    name: PromptSource, source: Source, session_id: str
) -> list[PromptFragment] | SessionWarning:
    try:
        return source()
    except Exception as error:  # noqa: BLE001 — a failed source is recorded, not raised
        return SessionWarning(
            session_id=session_id,
            kind=SessionWarningKind.FRAGMENT_SOURCE_FAILED,
            seed_tokens=0,
            driver_context_tokens=0,
            source_name=str(name),
            detail=describe_error(error),
        )


def _of_generation(fragment: PromptFragment, generation: object) -> PromptFragment:
    if generation is None:
        return fragment
    provenance = {**fragment.provenance, "generation": generation}
    return msgspec.structs.replace(fragment, provenance=provenance)


def _change_events(
    session_id: str, sources: dict[PromptSource, Source], changed: Mapping[str, Any]
) -> Iterator[SessionChanged | SessionWarning | PromptFragment]:
    for change in changed["changes"]:
        yield SessionChanged(
            field=str(change["field"]), old=str(change["old"]), new=str(change["new"])
        )
    for name in [name for name in sources if name in changed["only"]]:
        written = _written_by(name, sources[name], session_id)
        if isinstance(written, SessionWarning):
            yield written
            continue
        cleared = PromptFragment(
            source=str(name), text="", precedence=0, provenance={"cleared": True}
        )
        for fragment in written or [cleared]:
            yield _of_generation(fragment, changed.get("generation"))


def session_prompt_producer_factory(
    *,
    session_id: str,
    sources: dict[PromptSource, Source],
    seed_warning: SessionWarning | None,
    continued_session: dict[str, Any] | None = None,
) -> Callable[[], Callable[[Mapping[str, Any]], AsyncIterator[Any]]]:
    def opening_events() -> Iterator[Any]:
        if seed_warning is not None:
            yield seed_warning
        for name, source in sources.items():
            written = _written_by(name, source, session_id)
            yield from [written] if isinstance(written, SessionWarning) else written
        if continued_session is not None:
            yield from continued_session_events(continued_session)

    async def _session_prompt(given: Mapping[str, Any]) -> AsyncIterator[Any]:
        is_change = given.get("changes") is not None
        for event in _change_events(session_id, sources, given) if is_change else opening_events():
            yield event

    return lambda: _session_prompt
```

2. The baseline:

```
uv run --project . python scripts/check_complexity.py --prune
```

### Content assertions

- `sh -c '! grep -nE "K[0-9]{3}|hasattr|change_run" topologies/session/prompt_assembly/session_prompt_producer.py'`
- `sh -c '! grep -n "session_prompt_producer" scripts/complexity_baseline.json'`
- `git diff --exit-code -- tests/orchestration/fixtures`

### Command exit codes

- `uv run --project . ruff check topologies/session/prompt_assembly` returns 0
- `uv run --project . ruff format --check topologies/session/prompt_assembly` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904 topologies/session/prompt_assembly/session_prompt_producer.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/prompt_assembly/session_prompt_producer.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/prompts tests/orchestration/session/test_settings_change.py tests/orchestration/session/test_session_producers.py tests/orchestration/applications/test_golden_master.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_settings_change.py` and `test_fragment_source_failure.py` pin the events of a change and of a source that fails.

## rules

- 12: `msgspec.structs.replace` copies a fragment with one field changed.
- 14: one body did two jobs, and six of its lines asked which.
- 16: the input is `{}` when the session opens and what `change_input` builds when a setting changed.

## done criteria

What a session writes when it opens reads without a word of a change.

## notes

`change_input` gives the generation as a whole number. One test gives none, and its fragments stay without one.

A source runs when its turn comes to write and not before, as today: both functions are generators.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
