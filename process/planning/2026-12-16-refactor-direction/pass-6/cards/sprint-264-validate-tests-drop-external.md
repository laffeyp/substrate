---
id: 264
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 264 — validate tests drop Topology.external

## scope

`tests/substrate_command_line/test_validate.py` constructs topologies without `external=`. The `complete` fixture still validates. `with_an_external_event` goes: it existed only to pass `external=(Letter,)`.

## prerequisites

- Pass 6 src card 009 removes `Topology.external` (`DECK-src.md`).

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- `src/substrate/topology/topology.py` as card 009 leaves it
- `tests/substrate_command_line/test_validate.py`

## signal contract

### Emits

- none — behavior-preserving for the topologies that can run without `external`

### Consumes

- the files under `context_files`

### Invariants

- `test_a_missing_termination_policy_is_noted`, `test_what_no_run_can_drive_is_refused`, and `test_a_trigger_on_an_event_nothing_emits_is_refused` are unchanged.
- `complete` still prints one Producer, one Trigger, one TerminationPolicy.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_command_line/test_validate.py`

### Edits

**`_rewriting_on`.** Replace:

```python
def _rewriting_on(event_type: type[Struct], external: tuple[type[Struct], ...] = ()) -> Topology:
    rewrite = Trigger(
        on=event_type, start=_WRITER, input=lambda context: context.event.text, policy=Once()
    )
    return Topology(
        producers=(_WRITER,),
        initial=(Initial(_WRITER, "tides"),),
        triggers=(rewrite,),
        termination=quiescence(),
        external=external,
    )


complete = _rewriting_on(Note)
with_an_external_event = _rewriting_on(Letter, external=(Letter,))
```

with:

```python
def _rewriting_on(event_type: type[Struct]) -> Topology:
    rewrite = Trigger(
        on=event_type, start=_WRITER, input=lambda context: context.event.text, policy=Once()
    )
    return Topology(
        producers=(_WRITER,),
        initial=(Initial(_WRITER, "tides"),),
        triggers=(rewrite,),
        termination=quiescence(),
    )


complete = _rewriting_on(Note)
```

**Module-level `Letter`.** Delete the class at lines 23–24:

```python
class Letter(Struct, frozen=True):
    text: str
```

The `_UNDECLARED_EVENT` string still defines its own `Letter`.

**Count test.** Replace:

```python
@pytest.mark.parametrize("attribute", ["complete", "with_an_external_event"])
def test_the_parts_of_a_topology_that_can_run_are_counted(attribute: str) -> None:
    result = _validate(f"{__file__}:{attribute}")
```

with:

```python
def test_the_parts_of_a_topology_that_can_run_are_counted() -> None:
    result = _validate(f"{__file__}:complete")
```

Keep the assertions on stdout.

**C12.** `with_an_external_event` named `Topology.external`, which card 009 removes. The remaining `complete` case is the same count. No other test used that fixture.

### Content assertions

- `sh -c '! git grep -n external= -- tests/substrate_command_line/test_validate.py'`
- `sh -c '! git grep -n with_an_external_event -- tests/substrate_command_line/test_validate.py'`
- `grep -q 'f"{__file__}:complete"' tests/substrate_command_line/test_validate.py`

C11a on today's tree: `git grep -n 'external=external' -- tests/substrate_command_line/test_validate.py` exits 0 (line 43). The first assertion therefore fails today and passes after the edit.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_command_line/test_validate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_command_line/test_validate.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_command_line/test_validate.py -q` returns 0

## observation contract

None.

## rules

- 12: `Topology` has no `external` after card 009.
- C12: the dropped parametrize case named only that deleted parameter.

## done criteria

The file names no `external=` and the remaining validate tests pass.

## notes

S4 overflow. The file is not on `CHUNKS.md`. Coverage R2: after card 009 construction with `external=` raises.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Signal contract: none — behavior-preserving for topologies that already run without external.
- [x] Artifact contract is gradable.
- [x] One file, one concept.
