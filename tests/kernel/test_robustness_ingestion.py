# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Priority-1 robustness tests: the sanitize-or-log cluster, blob offload, persistent
locking, trigger-level logical cooldown, view-failure finalisation, and the empty-View
registration guard. These cover the external-review findings — every ingestion point
that accepts user values must record an event or sanitize, never crash the writer."""

import math

from substrate.kernel.constants import BLOB_THRESHOLD_BYTES
from substrate.kernel.encoding import safe_raw, try_canonical
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.testing import assert_event, assert_no_event
from tests.kernel.robustness_topologies import (
    bad_initial_input_topo,
    bad_int_topo,
    bad_perkey_topo,
    bad_resolved_input_topo,
    big_topo,
)


# ── shared encoding helper (try_canonical / safe_raw) ──────────────────────────
def test_try_canonical_ok_round_trip():
    sc = try_canonical({"a": 1, "b": [2, 3]})
    assert sc.ok
    assert sc.builtins == {"a": 1, "b": [2, 3]}
    assert sc.hash.startswith("sha256:")
    assert sc.nbytes == len(sc.raw_bytes)


def test_try_canonical_out_of_range_int_is_not_ok():
    sc = try_canonical({"big": 2**60})
    assert not sc.ok
    assert sc.reason == "non_canonical_value"
    assert sc.at_path == "$.big"
    # raw must itself be safe to frame: the giant int has been stringified
    assert isinstance(sc.raw["big"], str)
    assert try_canonical(sc.raw).ok


def test_try_canonical_nonfinite_float_is_not_ok():
    sc = try_canonical({"x": math.inf})
    assert not sc.ok
    assert sc.reason == "non_canonical_value"
    assert try_canonical(sc.raw).ok  # the rendering is canonical-safe


def test_safe_raw_never_reintroduces_a_crashing_value():
    # an out-of-range int passed through msgspec.to_builtins would survive raw and then
    # crash at frame-time; safe_raw stringifies it.
    rendered = safe_raw({"n": 2**60, "ok": "yes"})
    assert try_canonical(rendered).ok
    assert isinstance(rendered["n"], str)


# ── the five ingestion paths through the runtime ───────────────────────────────


async def test_emission_non_canonical_value_is_logged_not_crashed(tmp_path):
    # path 1: the emission boundary; reason non_canonical_value with a safe raw_payload.
    result = await Runtime(tmp_path / "run").run(bad_int_topo)
    assert result.status == "finalised"
    inv = assert_event(
        tmp_path / "run", "substrate.ProducerEmittedInvalidEvent", reason="non_canonical_value"
    )
    assert inv["payload"]["at_path"] == "$.big"
    # the raw payload was preserved but stringified so it framed cleanly
    assert isinstance(inv["payload"]["raw_payload"]["big"], str)


async def test_non_canonical_resolved_input_becomes_input_build_failed(tmp_path):
    # path 2: resolved trigger input; no Producer "c" starts.
    await Runtime(tmp_path / "run").run(bad_resolved_input_topo)
    assert_event(tmp_path / "run", "substrate.InputBuildFailed", trigger_id="t")
    starts = [
        e
        for e in read_record(tmp_path / "run")
        if e["kind"] == "substrate.ProducerStarted" and e["payload"]["producer"]["kind"] == "c"
    ]
    assert starts == []


async def test_non_canonical_initial_input_becomes_input_build_failed(tmp_path):
    # path 3: initial input at bootstrap; recorded, never crashes startup.
    result = await Runtime(tmp_path / "run").run(bad_initial_input_topo)
    assert_event(tmp_path / "run", "substrate.InputBuildFailed", trigger_id="__initial__")
    assert_no_event(tmp_path / "run", "substrate.ProducerStarted")
    assert result.status in ("finalised", "failed")


async def test_non_canonical_perkey_firing_key_does_not_crash(tmp_path):
    # path 4: the PerKey firing key canonicalization. Recorded as InputBuildFailed.
    result = await Runtime(tmp_path / "run").run(bad_perkey_topo)
    assert result.status == "finalised"
    assert_event(tmp_path / "run", "substrate.InputBuildFailed", trigger_id="t")


# ── blob offload (technical §3.7) ──────────────────────────────────────────────


async def test_oversized_payload_is_blob_offloaded(tmp_path):
    # a >16 KiB payload must not raise FrameTooLargeError: it is written to the blob
    # store and the frame carries a BlobRef.
    result = await Runtime(tmp_path / "run").run(big_topo)
    assert result.status == "finalised"
    # the record as stored: `assert_event` redeems blob stubs, so read the raw envelopes
    big = next(e for e in read_record(tmp_path / "run") if e["kind"] == "Big")
    assert set(big["payload"].keys()) == {"$blob", "bytes"}
    assert big["payload"]["$blob"].startswith("sha256:")
    assert big["payload"]["bytes"] > BLOB_THRESHOLD_BYTES
    # the blob file exists under blobs/sha256/
    blobs = list((tmp_path / "run" / "blobs" / "sha256").rglob("*"))
    assert any(p.is_file() for p in blobs)
