---
id: 569
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 569 — the catalog writes a manifest in one place

*Committed in substrate-ui.*

## scope

`SessionCatalog` in `topologies/session/session_management/session_catalog/catalog.py` writes a manifest and keeps it in its map in `_keep`, finds a known one in `_known`, and reads one folder of the boot scan in `_load`. The write stood five times in the class, and the refusal of an unknown session four times.

## prerequisites

- 567 (leaves `replace` and `atomic_write_json`)
- 568 (leaves the name index)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_management/session_catalog/catalog.py`
- `tests/orchestration/registry/test_catalog.py`, `test_boot_scan_concurrent.py`, `test_boot_scan_restart.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A create that is refused its name leaves no manifest and hands nothing over.
- The boot scan leaves alone a session that changed while its record was read, and lists the folders it skipped in the order of their names.
- A manifest in the folder of another session is kept under the session it names, and written back, when its status is stale, where it was read.
- Each `KeyError` has the text of today.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_management/session_catalog/catalog.py`

### Edits

1. `boot_scan`, the whole method. New, with the two methods after it:

```python
    def boot_scan(self) -> list[str]:
        skipped: list[str] = []
        with self._manifest_write_lock:
            self._names.merge_from_disk()
        for folder in sorted(self._base.iterdir()):
            path = folder / MANIFEST_FILENAME
            if folder.name == WORKTREES_FOLDER or not path.exists():
                continue
            if not self._load(folder.name, path):
                skipped.append(folder.name)
        with self._manifest_write_lock:
            self._names.prune(lambda session_id: session_id in self._manifests)
        return skipped

    def _load(self, folder_name: str, path: Path) -> bool:
        seen = self._manifests.get(folder_name)
        try:
            manifest = manifest_from_dict(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, KeyError, TypeError, ValueError):
            return False
        status = manifest.status
        if status is not SessionStatus.ENDED:
            status = scan_record_status(Path(manifest.record_root))
        with self._manifest_write_lock:
            if self._manifests.get(manifest.session_id) is not seen:
                return True
            if status is not manifest.status:
                manifest = replace(manifest, status=status)
                atomic_write_json(path, manifest_to_dict(manifest))
            self._manifests[manifest.session_id] = manifest
        return True

    def _known(self, session_id: str) -> SessionManifest:
        manifest = self._manifests.get(session_id)
        if manifest is None:
            raise KeyError(f"unknown session_id {session_id!r}")
        return manifest

    def _keep(self, manifest: SessionManifest) -> SessionManifest:
        path = self._base / manifest.session_id / MANIFEST_FILENAME
        atomic_write_json(path, manifest_to_dict(manifest))
        self._manifests[manifest.session_id] = manifest
        return manifest
```

2. In `create`. Old:

```python
            workspace = str(make_worktree(Path(workspace), branch, self._base / "wt" / session_id))
```

New:

```python
            place = self._base / WORKTREES_FOLDER / session_id
            workspace = str(make_worktree(Path(workspace), branch, place))
```

Old:

```python
        session_dir = self._base / session_id
        if name is not None:
            with self._names.claim(name, session_id):
                session_dir.mkdir(parents=True, exist_ok=True)
                atomic_write_json(session_dir / MANIFEST_FILENAME, manifest_to_dict(manifest))
                self._manifests[session_id] = manifest
        else:
            session_dir.mkdir(parents=True, exist_ok=True)
            atomic_write_json(session_dir / MANIFEST_FILENAME, manifest_to_dict(manifest))
            self._manifests[session_id] = manifest
        self._on_created(manifest)
        return manifest
```

New:

```python
        claimed: AbstractContextManager[None] = nullcontext()
        if name is not None:
            claimed = self._names.claim(name, session_id)
        with claimed:
            self._keep(manifest)
        self._on_created(manifest)
        return manifest
```

3. `set_name`, the whole method. New:

```python
    def set_name(self, session_id: str, name: str) -> SessionManifest:
        with self._manifest_write_lock:
            manifest = self._known(session_id)
            self._names.rename(session_id, manifest.name, name)
            return self._keep(replace(manifest, name=name))
```

4. `remove` and `update`, the two methods at the end of the file. New:

```python
    def remove(self, session_id: str) -> SessionManifest:
        with self._manifest_write_lock:
            manifest = self._known(session_id)
            if manifest.name is not None:
                self._names.release(manifest.name, session_id)
            (self._base / session_id / MANIFEST_FILENAME).unlink(missing_ok=True)
            del self._manifests[session_id]
            return manifest

    def update(self, session_id: str, **fields: object) -> SessionManifest:
        with self._manifest_write_lock:
            return self._keep(replace(self._known(session_id), **fields))
```

5. Its imports and a constant. Old:

```python
import json
import threading
import time
from collections.abc import Callable
from pathlib import Path
```

New:

```python
import json
import threading
import time
from collections.abc import Callable
from contextlib import AbstractContextManager, nullcontext
from pathlib import Path
```

Old:

```python
from topologies.session.workspace_access.git_rules import make_worktree


class SessionCatalog:
```

New:

```python
from topologies.session.workspace_access.git_rules import make_worktree

WORKTREES_FOLDER = "wt"


class SessionCatalog:
```

### Content assertions

- `sh -c 'test "$(grep -c "atomic_write_json(" topologies/session/session_management/session_catalog/catalog.py)" -eq 2'`
- `sh -c 'test "$(grep -c "unknown session_id" topologies/session/session_management/session_catalog/catalog.py)" -eq 1'`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_management/session_catalog/catalog.py` returns 0
- `uv run --project . ruff format --check topologies/session/session_management/session_catalog/catalog.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,S110 topologies/session/session_management/session_catalog/catalog.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_management/session_catalog/catalog.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/registry tests/orchestration/workspace tests/orchestration/session_ending tests/test_session_registry_boot_scan_preserves_ended.py tests/test_store_compatibility.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The tests of the registry create, name, rename, change and remove sessions, scan a folder with a broken manifest, and scan while a session changes.

## rules

- 12: one method writes a manifest, and one refuses an unknown session.
- 14: the boot scan goes through the folders, and `_load` reads one.

## done criteria

The catalog writes a manifest in `_keep` and, where it was read, in `_load`, and nowhere else.

## notes

`json.JSONDecodeError` is a `ValueError`, so the list of errors a broken manifest may raise is as wide as it was.

`atomic_write_json` makes the folder of the file, so `_keep` needs no `mkdir`.

A folder of the base that is a file has no `manifest.json` under it, so the question whether it is a folder is gone.

`session_worktree_diff` in `git_rules.py` names the same folder, `wt`, from the side of the workspace, which may not import the catalog.

`make_worktree` still runs before the name is claimed, as today.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module, one concept.
