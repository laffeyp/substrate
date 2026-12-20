---
id: 423
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 423 — the workspace routes have a module of errors

*Committed in substrate-ui.*

## scope

`daemon/workspace/exceptions.py` holds `SearchQueryError` and `WorkspaceConflictError`. `listing.py` and `read.py` define none, and the search, the two route modules, two tests and the parity gate take them from there.

## prerequisites

- 422 (changes `daemon/workspace/routes_search.py` and `routes_write.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Errors, internal code, tooling"
- `daemon/workspace/listing.py`, `daemon/workspace/read.py`
- `daemon/workspace/search.py`, `routes_search.py`, `routes_write.py`
- `harness/file_service_parity.ts`, lines 4061–4110

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Both classes keep their names and stay a `ValueError`.
- A pattern that does not compile answers 400, and a file that changed since it was read answers 409.

## artifact contract

### Files created

- `daemon/workspace/exceptions.py`

### Files modified

- `daemon/workspace/listing.py`, `daemon/workspace/read.py`
- by the command: `daemon/workspace/search.py`, `routes_search.py`, `routes_write.py`, `tests/test_session_search_434.py`, `tests/test_session_search_435.py`
- `harness/file_service_parity.ts`, two lines of the Python it runs
- `WORKING_AGREEMENT.md`, two rows and a new one

### Edits

Line numbers are those of `c8944615`.

**`daemon/workspace/exceptions.py`**, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The errors of a workspace's files: a search that cannot be read, and a save over a change."""

from __future__ import annotations


class SearchQueryError(ValueError):
    pass


class WorkspaceConflictError(ValueError):
    pass
```

**`daemon/workspace/listing.py`**, line 12. Old:

```python
from topologies.session.workspace_access.folder import workspace_target
```

New:

```python
from daemon.workspace.exceptions import SearchQueryError
from topologies.session.workspace_access.folder import workspace_target
```

Lines 41–43. The class goes:

```python
class SearchQueryError(ValueError):
    pass


```

**`daemon/workspace/read.py`**, lines 27–29. The class goes:

```python
class WorkspaceConflictError(ValueError):
    pass


```

**The readers:**

```
perl -pi -e 's/^from daemon\.workspace\.listing import SearchQueryError$/from daemon.workspace.exceptions import SearchQueryError/; s/^from daemon\.workspace\.listing import SearchQueryError, (.+)$/from daemon.workspace.exceptions import SearchQueryError\nfrom daemon.workspace.listing import $1/; s/^from daemon\.workspace\.read import WorkspaceConflictError, (.+)$/from daemon.workspace.exceptions import WorkspaceConflictError\nfrom daemon.workspace.read import $1/' daemon/workspace/search.py daemon/workspace/routes_search.py daemon/workspace/routes_write.py tests/test_session_search_434.py tests/test_session_search_435.py
uv run --project . ruff format daemon/workspace tests/test_session_search_434.py tests/test_session_search_435.py
```

**`harness/file_service_parity.ts`**, line 4063. Old:

```ts
  "from daemon.workspace import listing, search",
```

New:

```ts
  "from daemon.workspace import exceptions, search",
```

Line 4102. Old:

```ts
  "    except listing.SearchQueryError as exc:",
```

New:

```ts
  "    except exceptions.SearchQueryError as exc:",
```

**`WORKING_AGREEMENT.md`**, the row of `listing.py`. Old:

```
`WORKSPACE_WALK_MAX_FILES`, `SearchQueryError`, `workspace_files`,
```

New:

```
`WORKSPACE_WALK_MAX_FILES`, `workspace_files`,
```

The row of `read.py`. Old:

```
Interface: `file_sha256`, `WorkspaceConflictError`, `workspace_read`,
```

New:

```
Interface: `file_sha256`, `workspace_read`,
```

Below the row of `read.py`, a new one:

```
| The daemon: the errors of a workspace's files: `SearchQueryError`, `WorkspaceConflictError` | `daemon/workspace/exceptions.py` | A pattern or a glob that does not compile, answered 400; a file that changed since it was read, or is not in the encoding the save names, answered 409. Writes no state. |
```

### Content assertions

- `sh -c '! git grep -nE "workspace\.(listing|read) import .*(SearchQueryError|WorkspaceConflictError)|listing\.SearchQueryError" -- "*.py" "*.ts"'`
- `sh -c '! grep -nE "^class .*(Exception|Error)\)" daemon/workspace/listing.py daemon/workspace/read.py'`

### Command exit codes

- `uv run --project . ruff check daemon tests/test_session_search_434.py tests/test_session_search_435.py` returns 0
- `uv run --project . ruff format --check daemon tests/test_session_search_434.py tests/test_session_search_435.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400 daemon/workspace/exceptions.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check daemon/workspace/exceptions.py daemon/workspace/listing.py daemon/workspace/read.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `npx tsc -p harness` returns 0
- `npx prettier --check --log-level warn harness/file_service_parity.ts` returns 0
- `uv run --project . python -m pytest tests/test_session_search_434.py tests/test_session_search_435.py tests/test_file_routes_search.py tests/test_file_routes_write.py tests/test_workspace_write_387.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0
- `sh -c 'FILE_PARITY_ONLY=search UV_PYTHON=3.14.4 UV_PROJECT_ENVIRONMENT=/tmp/python314 npx tsx harness/file_service_parity.ts'` returns 0

## observation contract

The search group of the parity gate runs the Python this card changes: it compiles the same patterns with the daemon's `search_regex` and with the service host, and compares what each refuses.

## rules

- 6: the package's errors stand in its errors module.

## done criteria

`daemon/workspace/` defines its errors in `exceptions.py` and nowhere else.

## notes

The gate holds Python in strings of a TypeScript file, so neither mypy nor a search of `.py` files finds it there. `git add daemon/workspace/exceptions.py` before the gates that list tracked files.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One home and its two old places, the readers by one command, one concept.
