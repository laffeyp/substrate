# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 094: boot_scan reads no record to derive turn indexes.

Regression for the 2026-10-01 measurement: the eager per-session record scan
was 6.9 of 7.1 s of boot over 3,079 sessions. The index is now derived on
first use, once per session.
"""

from __future__ import annotations

from pathlib import Path

from substrate.session import registry as sr


def test_turn_index_is_derived_lazily_once(tmp_path: Path, monkeypatch) -> None:
    first = sr.SessionRegistry(base=tmp_path)
    first.create(
        session_id="s_0123456789abcdef",
        name=None,
        driver="deterministic",
        workspace=str(tmp_path / "ws"),
        workspace_shape="flat",
        bundle=None,
        seed="0",
    )

    calls: list[Path] = []
    monkeypatch.setattr(sr, "_next_turn_index_from_record", lambda root: calls.append(root) or 3)

    reborn = sr.SessionRegistry(base=tmp_path)
    reborn.boot_scan()
    assert calls == [], "boot_scan must not read records for turn indexes"

    assert reborn.next_turn_index("s_0123456789abcdef") == 3
    assert reborn.next_turn_index("s_0123456789abcdef") == 3
    assert len(calls) == 1, "the record is read once, on first use"

    reborn.advance_turn_index("s_0123456789abcdef")
    assert reborn.next_turn_index("s_0123456789abcdef") == 4
    assert len(calls) == 1

    assert reborn.next_turn_index("s_unknown") == 0


def test_turn_index_scan_redeems_only_user_message_blobs(tmp_path: Path, monkeypatch) -> None:
    """The scan reads the record raw and reads the blob store for the UserMessage stub only,
    not for the blobbed PromptComposed."""
    import json

    from substrate.kernel.constants import BLOB_THRESHOLD_BYTES
    from substrate.kernel.log import framing
    from substrate.kernel.log.blobstore import BlobStore
    from substrate.session.structs import UserMessage

    root = tmp_path / "record"
    root.mkdir()
    store = BlobStore(root)
    big = "z" * (BLOB_THRESHOLD_BYTES + 1)
    user_ref = store.put(json.dumps({"text": big, "turn_index": 1}).encode())
    composed_ref = store.put(json.dumps({"prompt": big}).encode())
    envelopes = [
        {"seq": 0, "kind": UserMessage.__name__, "payload": {"text": "q", "turn_index": 0}},
        {
            "seq": 1,
            "kind": UserMessage.__name__,
            "payload": {"$blob": user_ref.sha256, "bytes": user_ref.bytes},
        },
        {
            "seq": 2,
            "kind": "PromptComposed",
            "payload": {"$blob": composed_ref.sha256, "bytes": composed_ref.bytes},
        },
    ]
    (root / "events-000001.jsonl").write_bytes(b"".join(framing.frame(e) for e in envelopes))

    redeemed: list[object] = []
    real = sr.resolve_blob_payload

    def counting(payload, record_root):
        out = real(payload, record_root)
        if payload is not out:
            redeemed.append(payload)
        return out

    monkeypatch.setattr(sr, "resolve_blob_payload", counting)
    fetched: list[str] = []
    real_get = BlobStore.get

    def counting_get(self, ref):
        fetched.append(ref.sha256)
        return real_get(self, ref)

    monkeypatch.setattr(BlobStore, "get", counting_get)

    assert sr._next_turn_index_from_record(root) == 2
    assert fetched == [user_ref.sha256], "only the UserMessage blob is read from the store"
    assert len(redeemed) == 1
