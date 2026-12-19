---
id: 054
status: pending
phase: 4
pass_kind: functional
---

# Sprint 054 — the old helpers of the command line go

## scope

`cli/utils.py` loses `_err`, `_load_attr`, `_producer_label`, `_format_event_line` and `_drive_maybe_tailing`, which no module calls after cards 045 to 053. Its docstring names what it holds.

## prerequisites

- 045, 046, 047, 048, 049, 050, 051, 052 (leave the old names)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/cli/utils.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No command changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/utils.py`

### Edits

**`src/substrate/cli/utils.py`**, line 3. Old:

```python
"""Holds what the commands share: exit codes, stderr output, module loading and event lines."""
```

New:

```python
"""Holds what the commands share: exit codes, options, stderr, loading, event lines and runs."""
```

**`src/substrate/cli/utils.py`**, the console, as card 043 leaves it. Old:

```python
console = Console(stderr=True, markup=False, soft_wrap=True)
_err = console
```

New:

```python
console = Console(stderr=True, markup=False, soft_wrap=True)
```

**`src/substrate/cli/utils.py`**, the end of `load_topology`, as card 041 leaves it. Old:

```python
    return topology


def _load_attr(spec: str) -> Any:
    return load_attribute(spec)
```

New:

```python
    return topology
```

**`src/substrate/cli/utils.py`**, after `format_event_line`, as card 042 leaves it. Old:

```python
    return f"seq={event.seq:<5} {event.kind:<34} {'  '.join(fields)}"


def _producer_label(ref: dict[str, Any] | None) -> str:
    if not isinstance(ref, dict):
        return ""
    kind = ref.get("kind", "?")
    inst = ref.get("instance")
    return f"{kind}[{inst}]" if inst else str(kind)


def _format_event_line(env: dict[str, Any]) -> str:
    seq = env.get("seq")
    kind = str(env.get("kind", ""))
    payload = env.get("payload") or {}
    ref = env.get("producer")
    bits: list[str] = []
    if ref:
        bits.append(f"producer={_producer_label(ref)}")
    if isinstance(payload, dict):
        for k, v in payload.items():
            if k in ("topology", "schemas", "baseline"):
                continue
            bits.append(f"{k}={v}")
    return f"seq={seq:<5} {kind:<34} {'  '.join(bits)}"
```

New:

```python
    return f"seq={event.seq:<5} {event.kind:<34} {'  '.join(fields)}"
```

**`src/substrate/cli/utils.py`**, the end of the file, as card 043 leaves it. Old:

```python
    click.echo(str(record_root))
    sys.exit(code)


async def _drive_maybe_tailing(coro: Any, record_root: Path, tail_live: bool, verbose: bool) -> Any:
    if not tail_live:
        return await coro

    run_task = asyncio.ensure_future(coro)
    live = attach(record_root, poll_ms=20)

    def _drain() -> None:
        for env in live.read_new():
            if not verbose and is_reserved(str(env.get("kind", ""))):
                continue
            _err.print(_format_event_line(env))

    async def _stream() -> None:
        while True:
            _drain()
            await asyncio.sleep(0.02)

    stream_task = asyncio.ensure_future(_stream())
    try:
        result = await run_task
    finally:
        stream_task.cancel()
        try:
            await stream_task
        except asyncio.CancelledError:
            pass
        _drain()
    return result
```

New:

```python
    click.echo(str(record_root))
    sys.exit(code)
```

### Content assertions

- `sh -c '! grep -rnE "_err\.print|_load_attr|_producer_label|_format_event_line|_drive_maybe_tailing" src/substrate/cli tests/cli'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 src/substrate/cli/utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: code nobody uses is deleted.
- 20: the printer that was cancelled, with its cancellation caught and dropped, goes with it.

## done criteria

`cli/utils.py` holds each helper once, under one name.

## notes

The old names are private to the package, so no importer outside it needs them: `git grep` for the five names over both repositories, outside `process/`, finds only `src/substrate/cli/`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
