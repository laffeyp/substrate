---
id: 031
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 031 — frame and RecordWriter.append take an Event only

## scope

The signatures of `framing.frame` and `RecordWriter.append` name `Event` alone. This ends the parallel change cards 012 and 013 began, and finishes both files.

## prerequisites

- 014, 015, 018, 020 (move every caller to Events)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1
- `src/substrate/record/framing.py`
- `src/substrate/record/record_writer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same bytes for the same event.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/framing.py`
- `src/substrate/record/record_writer.py`

### Edits

**`src/substrate/record/framing.py`**, as card 012 leaves it. Old:

```python
def frame(event: Event | dict[str, Any]) -> bytes:
```

New:

```python
def frame(event: Event) -> bytes:
```

**`src/substrate/record/record_writer.py`**, `append` as card 013 leaves it. Old:

```python
    def append(self, event: Event | dict[str, Any]) -> None:
        line = framing.frame(event)
        os.write(self._fd, line)
        self._seg_bytes += len(line)
        seq = event.seq if isinstance(event, Event) else int(event["seq"])
        if self._first_seq is None:
            self._first_seq = seq
        self._last_seq = seq
        self._maybe_fsync()
```

New:

```python
    def append(self, event: Event) -> None:
        line = framing.frame(event)
        os.write(self._fd, line)
        self._seg_bytes += len(line)
        if self._first_seq is None:
            self._first_seq = event.seq
        self._last_seq = event.seq
        self._maybe_fsync()
```

### Content assertions

- `grep -q "^def frame(event: Event) -> bytes:$" src/substrate/record/framing.py`
- `grep -q "    def append(self, event: Event) -> None:$" src/substrate/record/record_writer.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/framing.py src/substrate/record/record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/record/framing.py src/substrate/record/record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/framing.py src/substrate/record/record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record tests/runtime/test_append_at_rest.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 16: an event has one form when it is written, `def append(self, event: Event) -> None:`.

## done criteria

No signature on the writing path accepts a dict.

## notes

`frame` reads the plain form of its argument, so at run time a dict of the six fields still gives the same bytes. `substrate-ui/tests/orchestration/registry/test_boot_scan_restart.py:105–120` relies on that, and its tests may not change in this pass.

`Any` stays imported in both files, for the frames `verify_line` and `recover` return and for the manifest.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
