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
