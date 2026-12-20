---
id: 572
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 572 — the list of sessions trusts its own rows

*Committed in substrate-ui.*

## scope

`topologies/session/session_management/session_catalog/status_buckets.py` makes a row from a manifest in one function, knows the bucket of each status from a table, and no longer asks its own rows what type they have.

## prerequisites

- 567 (the status of a manifest is a `SessionStatus`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_management/session_catalog/status_buckets.py`
- `topologies/session/workspace_access/recent_workspaces.py`
- `daemon/sessions/routes_catalog.py`
- `tests/test_server_session_list.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The four buckets stand in the order live, parked, ended, interrupted, and each is there when it is empty.
- The sessions of a workspace come newest first, and those made at the same time in the order of `STATUS_ORDER`.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_management/session_catalog/status_buckets.py`

### Edits

1. From `STATUS_ORDER` to the end of the file. New:

```python
STATUS_ORDER = ("live", "parked", "interrupted", "ended")

_BUCKET_OF = {
    SessionStatus.RUNNING: "live",
    SessionStatus.PARKED: "parked",
    SessionStatus.ENDED: "ended",
    SessionStatus.INTERRUPTED: "interrupted",
}


def _row(manifest: SessionManifest) -> dict[str, Any]:
    return {
        "session_id": manifest.session_id,
        "name": manifest.name,
        "driver": manifest.driver,
        "workspace": manifest.workspace,
        "workspace_shape": manifest.workspace_shape,
        "record": manifest.record_root,
        "created_at": manifest.created_at,
        "bundle": manifest.bundle,
    }


def sessions_by_status(manifests: Iterable[SessionManifest]) -> dict[str, list[dict[str, Any]]]:
    buckets: dict[str, list[dict[str, Any]]] = {bucket: [] for bucket in _BUCKET_OF.values()}
    for manifest in manifests:
        buckets[_BUCKET_OF[manifest.status]].append(_row(manifest))
    return buckets


def _is_in(workspace: str, folder: str) -> bool:
    if workspace == folder:
        return True
    sessions_folder = canonical_workspace(str(state_folders.sessions_base()))
    return folder == sessions_folder and is_per_session_sandbox(workspace)


def by_workspace(
    manifests: Iterable[SessionManifest], target: str, offset: int, limit: int
) -> dict[str, Any]:
    folder = canonical_workspace(target)
    buckets = sessions_by_status(manifests)
    rows = [
        {**row, "workspace": workspace, "status": bucket}
        for bucket in STATUS_ORDER
        for row in buckets[bucket]
        if _is_in(workspace := canonical_workspace(row["workspace"]), folder)
    ]
    rows.sort(key=lambda row: row["created_at"], reverse=True)
    return {
        "rows": rows[offset : offset + limit],
        "total": len(rows),
        "offset": offset,
        "limit": limit,
    }
```

2. `uv run --project . ruff format topologies/session/session_management/session_catalog/status_buckets.py`

### Content assertions

- `sh -c '! grep -n "isinstance" topologies/session/session_management/session_catalog/status_buckets.py'`
- `uv run --project . python -c 'from topologies.session.session_management.session_catalog.status_buckets import STATUS_ORDER, sessions_by_status; assert list(sessions_by_status([])) == ["live", "parked", "ended", "interrupted"] and set(STATUS_ORDER) == set(sessions_by_status([]))'`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_management/session_catalog/status_buckets.py` returns 0
- `uv run --project . ruff format --check topologies/session/session_management/session_catalog/status_buckets.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/session_management/session_catalog/status_buckets.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_management/session_catalog/status_buckets.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_server_session_list.py tests/test_workspaces_route.py tests/test_server_session_tags.py tests/test_server.py tests/orchestration/registry/test_by_name.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_server_session_list.py` and `test_workspaces_route.py` read the two lists from a served daemon.

## rules

- 13: the bucket of a status is a table.
- 16: a manifest is checked where it is read, and the code inside trusts its types.

## done criteria

Every status has its bucket, and a status with none is an error and not a session left out.

## notes

`manifest_from_dict` refuses a status that is not one of the four, and turns the workspace into a string and the time into a number, so the questions that are gone always had one answer.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module, one concept.
