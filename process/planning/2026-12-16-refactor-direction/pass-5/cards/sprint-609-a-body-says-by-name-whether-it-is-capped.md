---
id: 609
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 609 — a body says by name whether it is capped

*Committed in substrate-ui.*

## scope

`Exchange.read_json_body` in `backend/exchange.py` takes `capped` by name alone, the two saves that have no cap are found by a function of their own, and an unreadable length keeps its cause. `readable_within` in `backend/waits.py` says what it waits on.

## prerequisites

- 415, 419, 422, 601 (change `exchange.py`)

## context_files

- `../standards/python-form.md`, rules 14, 16, 18 and 19
- `../sdd-kit-3/AGENTS.md`
- `backend/exchange.py`, `backend/waits.py`
- `backend/trace.py`, `call_site`
- `tests/test_server_security_boundary_110.py`, `tests/test_no_size_limit_471.py`, `tests/test_daemon_descriptor_bound.py`

## signal contract

### Emits

- none — behavior-preserving. `API_REFUSED.cause` stays `_refuse_foreign_host` for the refusals of that method.

### Consumes

- the files under `context_files`

### Invariants

- The answers 400, 403, 404 and 413, their texts and their headers stay.
- A `PUT` of a file and the record of a save have no cap; every other body has one of 4 MiB.

## artifact contract

### Files created

- none

### Files modified

- `backend/exchange.py`, `backend/waits.py`

### Edits

1. **`backend/exchange.py`**. Below `RECORD_TORN`, as card 415 leaves it. Old:

```python
RECORD_TORN = "record_torn"
```

New:

```python
RECORD_TORN = "record_torn"
_UNCAPPED_ROUTES = {
    "PUT": re.compile(r"/api/session/[^/]+/file"),
    "POST": re.compile(r"/api/session/[^/]+/file/written"),
}


def _is_uncapped(method: str, route: str) -> bool:
    pattern = _UNCAPPED_ROUTES.get(method)
    return pattern is not None and pattern.fullmatch(route) is not None
```

In `declared_length`. Old:

```python
        except ValueError:
            raise BadContentLengthError(f"Content-Length is not an integer: {raw!r}") from None
```

New:

```python
        except ValueError as error:
            raise BadContentLengthError(f"Content-Length is not an integer: {raw!r}") from error
```

In `_refuse_foreign_host`. Old:

```python
        route = unquote(urlparse(self.path).path)
        saving = (self.command == "PUT" and re.fullmatch(r"/api/session/[^/]+/file", route)) or (
            self.command == "POST" and re.fullmatch(r"/api/session/[^/]+/file/written", route)
        )
        try:
```

New:

```python
        route = unquote(urlparse(self.path).path)
        try:
```

Old:

```python
        if not saving and declared > _MAX_BODY_BYTES:
```

New:

```python
        if declared > _MAX_BODY_BYTES and not _is_uncapped(self.command, route):
```

In `read_json_body`. Old:

```python
    def read_json_body(self, capped: bool = True) -> dict[str, Any]:
```

New:

```python
    def read_json_body(self, *, capped: bool = True) -> dict[str, Any]:
```

2. **`backend/waits.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Waiting on a descriptor: whether it is readable within a timeout."""

from __future__ import annotations

import selectors
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from _typeshed import FileDescriptorLike


def readable_within(fileobj: FileDescriptorLike, timeout: float) -> bool:
    with selectors.DefaultSelector() as selector:
        selector.register(fileobj, selectors.EVENT_READ)
        return bool(selector.select(timeout))
```

### Content assertions

- `grep -q "def read_json_body(self, \*, capped: bool = True)" backend/exchange.py`
- `sh -c '! git grep -nE "read_json_body\((True|False)" -- "*.py"'`
- `uv run --project . python -c 'from backend.exchange import _is_uncapped as free; assert free("PUT", "/api/session/s1/file") and free("POST", "/api/session/s1/file/written"); assert not free("POST", "/api/session/s1/file") and not free("PUT", "/api/session/s1/file/written") and not free("GET", "/api/session/s1/file")'`

### Command exit codes

- `uv run --project . ruff check backend/exchange.py backend/waits.py` returns 0
- `uv run --project . ruff format --check backend/exchange.py backend/waits.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,N801,N802,N806,E722,BLE001,S110,B904 backend/exchange.py backend/waits.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/exchange.py backend/waits.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/test_server_security_boundary_110.py tests/test_no_size_limit_471.py tests/test_handler_dispatch.py tests/test_server_faults.py tests/test_file_routes_guards.py tests/test_file_routes_write.py tests/test_file_written_route.py tests/test_daemon_descriptor_bound.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_no_size_limit_471.py` saves a file over the cap through a served backend, and `test_server_security_boundary_110.py` reads the 413 and the 403.

## rules

- 14: no boolean is given by place.
- 16: what can be waited on has the type the standard library's stubs give it.
- 18: whether a route is capped is decided by a function of its method and its path.
- 19: the cause of a bad length is kept.

## done criteria

No code of the standard finds anything in the two files.

## notes

`_refuse_foreign_host` refuses a foreign host, a foreign origin, a bad length and a body that is too large. It stays one method: the trace gives the name of the method that answers as the `cause` of a refusal, and four methods would write four causes.

`_typeshed` is read by mypy alone and is in no installed package, so its import stands under `TYPE_CHECKING`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two modules, one concept.
