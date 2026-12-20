---
id: 567
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 567 — a manifest is checked where it is read

*Committed in substrate-ui.*

## scope

`topologies/session/session_management/session_catalog/manifest.py`: the imports stand at the top, the three controls are checked by one function, and `manifest_from_dict` gives a `status` that is a `SessionStatus`, as the field says. `manifest_file.py` takes an `object` to write. Every manifest on disk reads as it did and is written as it was.

## prerequisites

- 552 (the face of `session_vocabulary/` loads without `session_catalog/`)
- 553

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_management/session_catalog/manifest.py`, `manifest_file.py`
- `topologies/session/session_vocabulary/controls.py`
- `tests/orchestration/registry/test_manifest_on_disk.py`
- `tests/orchestration/session/test_handoff_control.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The handoff is checked first, then the length, then the tone, and each refusal has the text of today.
- A manifest with an unknown status, or with tools that are no list, is refused with the text of today, and the boot scan skips it.
- A manifest that lacks an optional key, or holds an empty role, reads with the default it reads with today.
- The keys, the values and the order of `manifest.json` do not change.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_management/session_catalog/manifest.py`
- `topologies/session/session_management/session_catalog/manifest_file.py`
- `tests/orchestration/registry/test_manifest_on_disk.py`, three tests more
- `scripts/baselines/names.json`, one line goes

### Edits

1. **`manifest.py`**, its imports. Old:

```python
from topologies.session.session_records.run_lineage.run_record import ParentLink
from topologies.session.session_records.run_lineage.run_record import RunRecord
```

New:

```python
from topologies.session.session_records.run_lineage.run_record import ParentLink
from topologies.session.session_records.run_lineage.run_record import RunRecord
from topologies.session.session_vocabulary.controls import Control
from topologies.session.session_vocabulary.controls import HandoffPosition
from topologies.session.session_vocabulary.controls import LengthPosition
from topologies.session.session_vocabulary.controls import TonePosition
```

2. `check_controls`, the whole function. New:

```python
def _check_position(control: Control, positions: type[StrEnum], given: str | None) -> None:
    if given is None:
        return
    try:
        positions(given)
    except ValueError as exc:
        raise ValueError(
            f"{control} must be one of {[position.value for position in positions]}; got {given!r}"
        ) from exc


def check_controls(length: str | None, tone: str | None, handoff: str | None = None) -> None:
    _check_position(Control.HANDOFF, HandoffPosition, handoff)
    _check_position(Control.LENGTH, LengthPosition, length)
    _check_position(Control.TONE, TonePosition, tone)
```

3. In `manifest_to_dict`, the import and the blank line after it go:

```python
    from topologies.session.session_vocabulary.controls import Control

```

4. From `_VALID_STATUS` to the end of the file. New:

```python
def _status_of(raw: str) -> SessionStatus:
    try:
        return SessionStatus(raw)
    except ValueError as exc:
        raise ValueError(
            f"manifest status={raw!r} not in {sorted(SessionStatus)}; manifest is corrupt"
        ) from exc


def _tools_of(raw: object) -> tuple[str, ...] | None:
    if raw is None:
        return None
    if not isinstance(raw, (list, tuple)):
        raise ValueError(f"manifest tools={raw!r} must be a list of strings or absent")
    return tuple(str(tool) for tool in raw)


def _text_or_none(value: object) -> str | None:
    return None if value is None else str(value)


def manifest_from_dict(d: dict[str, Any]) -> SessionManifest:
    parent = d.get("composite_of")
    driver_params = d.get("driver_params")
    return SessionManifest(
        status=_status_of(str(d["status"])),
        tools=_tools_of(d.get("tools")),
        session_id=str(d["session_id"]),
        name=d.get("name"),
        created_at=float(d["created_at"]),
        driver=str(d["driver"]),
        workspace=str(d["workspace"]),
        workspace_shape=str(d["workspace_shape"]),
        record_root=str(d["record_root"]),
        bundle=d.get("bundle"),
        seed=str(d["seed"]),
        role=str(d.get("role") or "default"),
        per_turn=str(d.get("per_turn") or ""),
        parent=None if parent is None else ParentLink(parent),
        driver_params=None if driver_params is None else dict(driver_params),
        length=_text_or_none(d.get(Control.LENGTH)),
        tone=_text_or_none(d.get(Control.TONE)),
        handoff=_text_or_none(d.get(Control.HANDOFF)),
        language=bool(d.get("language", True)),
        continued_session=_text_or_none(d.get("continued_session")),
    )


def replace(m: SessionManifest, **changes: object) -> SessionManifest:
    unknown = sorted(set(changes) - set(m.__struct_fields__))
    if unknown:
        raise TypeError(f"a manifest has no field {', '.join(unknown)}")
    data = manifest_to_dict(m)
    if "parent" in changes:
        parent = changes.pop("parent")
        data["composite_of"] = parent.session_id if isinstance(parent, ParentLink) else None
    return manifest_from_dict({**data, **changes})
```

5. **`manifest_file.py`**. Old:

```python
from pathlib import Path
from typing import Any

MANIFEST_FILENAME = "manifest.json"


def atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_str = tempfile.mkstemp(prefix=".tmp.", dir=str(path.parent))
    tmp = Path(tmp_str)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fp:
            json.dump(data, fp, indent=2, sort_keys=True)
            fp.flush()
            os.fsync(fp.fileno())
        tmp.replace(path)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
```

New:

```python
from pathlib import Path

MANIFEST_FILENAME = "manifest.json"


def atomic_write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(prefix=".tmp.", dir=str(path.parent))
    unfinished = Path(name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, sort_keys=True)
            file.flush()
            os.fsync(file.fileno())
        unfinished.replace(path)
    except BaseException:
        unfinished.unlink(missing_ok=True)
        raise
```

6. **`scripts/baselines/names.json`**. The line of `manifest_file.py` goes:

```json
  "substrate-ui/topologies/session/session_management/session_catalog/manifest_file.py": 2,
```

7. **`tests/orchestration/registry/test_manifest_on_disk.py`**, at the end of the file:

```python


def committed_manifest() -> dict[str, object]:
    held = json.loads((COMMITTED / "s_tree_root" / MANIFEST_FILENAME).read_bytes())
    assert isinstance(held, dict)
    return held


def test_a_manifest_of_the_first_keys_reads_with_the_defaults() -> None:
    later = {"tools", "role", "per_turn", "driver_params", "length", "tone", "handoff", "language"}
    old = {key: value for key, value in committed_manifest().items() if key not in later}

    manifest = manifest_from_dict(old)

    assert (manifest.role, manifest.per_turn, manifest.language) == ("default", "", True)
    assert manifest.tools is manifest.driver_params is manifest.length is manifest.handoff is None


def test_the_status_of_a_manifest_is_one_of_the_four() -> None:
    assert manifest_from_dict(committed_manifest()).status in list(SessionStatus)

    with pytest.raises(ValueError, match="status='gone' not in .*; manifest is corrupt"):
        manifest_from_dict({**committed_manifest(), "status": "gone"})


def test_tools_that_are_no_list_are_refused() -> None:
    with pytest.raises(ValueError, match="tools='bash' must be a list of strings or absent"):
        manifest_from_dict({**committed_manifest(), "tools": "bash"})
```

### Content assertions

- `sh -c '! grep -nE "^    from |type: ignore" topologies/session/session_management/session_catalog/manifest.py'`
- `git diff --exit-code HEAD -- tests/orchestration/fixtures`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_management/session_catalog tests/orchestration/registry/test_manifest_on_disk.py` returns 0
- `uv run --project . ruff format --check topologies/session/session_management/session_catalog tests/orchestration/registry/test_manifest_on_disk.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/session_management/session_catalog/manifest.py topologies/session/session_management/session_catalog/manifest_file.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_management/session_catalog/manifest.py topologies/session/session_management/session_catalog/manifest_file.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/registry tests/orchestration/session/test_handoff_control.py tests/orchestration/prompts/test_length_tone_controls.py tests/orchestration/test_modules_import_alone.py tests/test_server_session_list.py tests/test_server_session_patch.py tests/test_store_compatibility.py -q -p no:cacheprovider` returns 0

## observation contract

`test_a_loaded_manifest_is_written_back_byte_for_byte` reads and writes four committed manifests. The new tests read one with the first keys alone, and the two refusals.

## rules

- 9: no import stands in a function; nothing that `controls` loads imports the manifest.
- 12: one function checks the three controls.
- 16: the data of the file is turned into its types where it is read, the status among them.

## done criteria

A manifest read from disk holds a `SessionStatus`, and no `type: ignore` hides that it did not.

## notes

`SessionStatus` is a string, so a comparison, a key of a dict, a JSON value and a text with the status in it stay as they were. The writer saw `json` and msgspec write the same bytes for both.

`_status_of` is asked first in `SessionManifest(...)`, and the tools after it, so a manifest with several faults is refused for the one it is refused for today, but for a missing key: that raises `KeyError` as before, and the boot scan catches both.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two modules and a test, one concept.
