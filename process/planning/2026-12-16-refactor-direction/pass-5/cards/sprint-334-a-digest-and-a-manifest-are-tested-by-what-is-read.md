---
id: 334
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 334 — a crafted digest and a stated manifest are tested by what a reader gets

## scope

`test_blob_path_traversal.py` checks a crafted digest through `replay` and `BlobStore.get`, and `test_topology_manifest.py` checks a stated `initial_producers` by the value read. Neither names a private member.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/record/test_blob_path_traversal.py`
- `tests/record/test_topology_manifest.py`
- `src/substrate/record/replay.py`, lines 63–108
- `src/substrate/record/blobstore.py`
- `src/substrate/record/read_model.py`, lines 155–179

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No assertion goes but as the notes say, where each one that moves is named.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_blob_path_traversal.py`
- `tests/record/test_topology_manifest.py`

### Edits

**`test_blob_path_traversal.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a crafted record's `$blob` digest cannot reach a path outside the blob store."""

from pathlib import Path

import pytest

from substrate.encoding import sha256_hex
from substrate.event import BlobRef, Event
from substrate.event.kinds import TRIGGER_FIRED
from substrate.record.blobstore import BlobStore, is_blob_hex
from substrate.record.record_writer import RecordWriter
from substrate.record.replay import replay


def test_is_blob_hex_only_accepts_64_lowercase_hex() -> None:
    assert is_blob_hex("a" * 64)
    assert is_blob_hex("0123456789abcdef" * 4)
    assert not is_blob_hex("../../etc/passwd")
    assert not is_blob_hex("A" * 64)
    assert not is_blob_hex("a" * 63)
    assert not is_blob_hex("a" * 65)
    assert not is_blob_hex("/abs/path")


def test_replay_verifies_no_input_whose_digest_is_a_path(tmp_path: Path) -> None:
    secret = b"TOP-SECRET-CANARY"
    canary = tmp_path / "canary.txt"
    canary.write_bytes(secret)
    root = tmp_path / "rec"
    writer = RecordWriter(root)
    writer.append(
        Event(
            seq=0,
            kind=TRIGGER_FIRED,
            schema=f"{TRIGGER_FIRED}@1",
            producer=None,
            t=0.0,
            payload={
                "input_blob": {
                    "$blob": f"sha256:../../../../../..{canary}",
                    "bytes": len(secret),
                },
                "input_sha256": sha256_hex(secret),
            },
        )
    )
    writer.close()

    result = replay(root, "2")

    assert result.decisions_verified == 0
    assert result.mismatches == ()


def test_a_blob_store_refuses_a_digest_that_is_a_path(tmp_path: Path) -> None:
    store = BlobStore(tmp_path / "rec")

    with pytest.raises(ValueError, match="invalid blob digest"):
        store.get(BlobRef(sha256="sha256:../../etc/passwd", bytes=1))


def test_a_blob_store_gives_back_what_it_was_given(tmp_path: Path) -> None:
    store = BlobStore(tmp_path / "rec")

    reference = store.put(b"hello")

    assert store.get(reference) == b"hello"
```

**`test_topology_manifest.py`**. Old:

```python
def test_a_present_field_is_read_without_inferring(monkeypatch: pytest.MonkeyPatch) -> None:

    def _boom(self: Record) -> list[str]:
        raise AssertionError("inference ran for a manifest that states initial_producers")

    monkeypatch.setattr(Record, "_initial_firings", _boom)
    path = committed_record("fan_out_and_cancel")
    assert topology_graph(path).producers
    frames = list(read_record(path))
    frames[0]["payload"]["topology"]["initial_producers"] = []
    record = Record.of(frames)
    assert record.topology().initial_producers == []
    assert not any(n.is_initial for n in topology_graph(record).producers)
```

New:

```python
def test_a_present_field_is_read_and_not_the_firings() -> None:
    frames = list(read_record(committed_record("fan_out_and_cancel")))
    frames[0]["payload"]["topology"]["initial_producers"] = []

    record = Record.of(frames)

    assert _initial_firings(record)
    assert record.topology().initial_producers == []
    assert not any(n.is_initial for n in topology_graph(record).producers)
```

Old:

```python
def test_vocabulary_is_v08_with_its_ratified_proposals_and_the_stamp_is_08(
    repository_root: Path,
) -> None:
    signals = repository_root / "process" / "signals"
    current = json.loads((signals / "current.json").read_text())
    assert current["version"] == "0.8" and current["prior_version"] == "0.7"
    runstarted = next(t for t in current["tags"] if t["name"] == "substrate.RunStarted")
    topology_note = next(f["note"] for f in runstarted["payload"] if f["field"] == "topology")
    assert "initial_producers" in topology_note
    proposals: list[dict[str, Any]] = json.loads((signals / "proposals.json").read_text())[
        "proposals"
    ]
    entry = next(p for p in proposals if p["id"] == "P-MANIFEST-INITIAL-PRODUCERS")
    assert entry["kind"] == "PAYLOAD_FIELD_PROPOSED"
    assert entry["ratified"] is True and entry["ratified_into"] == "0.7"
    for proposal_id in ("P-RUNSTARTED-PREVIOUS-RUN-ID", "P-RUN-BOUNDARY-PER-RUN"):
        ratified = next(p for p in proposals if p["id"] == proposal_id)
        assert ratified["ratified"] is True and ratified["ratified_into"] == "0.8"
    assert any(field["field"] == "previous_run_id" for field in runstarted["payload"])
    assert VOCAB_VERSION == "0.8"
    record = Record.open(committed_record("fan_out_and_cancel"))
    run_started = next(e for e in record.events_raw() if e["kind"] == RUN_STARTED)
    assert run_started["payload"]["config"]["vocab_version"] == "0.8"
```

New:

```python
def _signals(repository_root: Path, name: str) -> dict[str, Any]:
    return json.loads((repository_root / "process" / "signals" / name).read_text())


def test_the_vocabulary_names_the_fields_of_run_started(repository_root: Path) -> None:
    current = _signals(repository_root, "current.json")

    tag = next(t for t in current["tags"] if t["name"] == RUN_STARTED)

    notes = {field["field"]: field["note"] for field in tag["payload"]}
    assert current["version"] == "0.8" and current["prior_version"] == "0.7"
    assert "initial_producers" in notes["topology"]
    assert "previous_run_id" in notes


@pytest.mark.parametrize(
    ("proposal_id", "kind", "version"),
    [
        ("P-MANIFEST-INITIAL-PRODUCERS", "PAYLOAD_FIELD_PROPOSED", "0.7"),
        ("P-RUNSTARTED-PREVIOUS-RUN-ID", "PAYLOAD_FIELD_PROPOSED", "0.8"),
        ("P-RUN-BOUNDARY-PER-RUN", "INVARIANT_PROPOSED", "0.8"),
    ],
)
def test_a_proposal_for_run_started_is_ratified(
    repository_root: Path, proposal_id: str, kind: str, version: str
) -> None:
    proposals = _signals(repository_root, "proposals.json")["proposals"]

    entry = next(p for p in proposals if p["id"] == proposal_id)

    assert entry["kind"] == kind
    assert entry["ratified"] is True and entry["ratified_into"] == version


def test_a_record_is_stamped_with_the_vocabulary_of_the_library() -> None:
    record = Record.open(committed_record("fan_out_and_cancel"))

    run_started = next(e for e in record.events_raw() if e["kind"] == RUN_STARTED)

    assert VOCAB_VERSION == "0.8"
    assert run_started["payload"]["config"]["vocab_version"] == "0.8"
```

### Content assertions

- `sh -c '! grep -nE "_UNRESOLVABLE|_resolved_input_hash|_path_for|setattr" tests/record/test_blob_path_traversal.py tests/record/test_topology_manifest.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_blob_path_traversal.py tests/record/test_topology_manifest.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/record/test_blob_path_traversal.py tests/record/test_topology_manifest.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_blob_path_traversal.py tests/record/test_topology_manifest.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_blob_path_traversal.py tests/record/test_topology_manifest.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 21: each test uses what a reader of a record uses, and checks one behavior.
- 12: `RecordWriter` writes the crafted record; `BlobRef` is what `BlobStore.get` takes.

## done criteria

Neither file names a private member, in code or in a string.

## notes

- E4 diagnosis, 2026-12-20: an isolated installed-Ruff probe of `def f() -> dict[str, Any]` passes ANN401; the reported lint conflict was not reproduced. `_signals` reads heterogeneous JSON metadata documents, not one runtime record with a fixed field set, so it retains the raw mapping returned by the JSON reader. The consuming tests check the fields relevant to each document. No lint exemption or source-code change is required; execute the card's actual checks.

- `_resolved_input_hash(...) == _UNRESOLVABLE` is seen as `decisions_verified == 0`: `replay` leaves out a firing whose input it cannot resolve. The crafted record states the hash of the canary, so a store that followed the path without checking it would verify one decision.
- `store._path_for("../../etc/passwd")` is the first thing `store.get` does with a digest.
- `ruff` did not see `monkeypatch.setattr(Record, "_initial_firings", …)`, because the name is in a string. The new test gives a record whose field says "none" and whose firings say otherwise; `_initial_firings` there is the test file's own function.
- `assert topology_graph(path).producers` is asserted, with more, by `test_is_initial_matches_the_old_inference`, for the same record.
- The test of the vocabulary held three behaviors, and is three tests.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
