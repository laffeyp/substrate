# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the lock on a persistent record, Trigger cooldowns and the blob of an oversized input."""

import pytest

from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
from substrate.exceptions import BusLockedError
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from tests.runtime.robustness_topologies import (
    big_resolved_topo,
    cooldown_topo,
    cooldown_two_topo,
    count_to_three_ok,
    perkey_cooldown_topo,
)


async def test_persistent_lock_blocks_a_second_runtime(tmp_path):
    root = tmp_path / "persist"
    import time as _time

    from substrate.record import locking

    fd = locking.acquire_lock(root, start_time=_time.time())
    try:
        with pytest.raises(BusLockedError):
            await Runtime(root, persistent=True).run(count_to_three_ok)
    finally:
        locking.release_lock(fd)


async def test_persistent_run_acquires_and_releases(tmp_path):
    root = tmp_path / "persist2"
    r1 = await Runtime(root, persistent=True).run(count_to_three_ok)
    assert r1.status == "finalised"
    r2 = await Runtime(root, persistent=True).run(count_to_three_ok)
    assert r2.status == "finalised"


async def test_trigger_logical_cooldown_suppresses_rapid_refire(tmp_path):
    await Runtime(tmp_path / "run").run(cooldown_topo)
    fired = [e for e in read_record(tmp_path / "run") if e["kind"] == "substrate.TriggerFired"]
    t_fired = [e for e in fired if e["payload"]["trigger_id"] == "t"]
    assert len(t_fired) == 1


async def test_logical_cooldown_counts_subscription_matched_appends(tmp_path):
    await Runtime(tmp_path / "run").run(cooldown_two_topo)
    fired = [
        e
        for e in read_record(tmp_path / "run")
        if e["kind"] == "substrate.TriggerFired" and e["payload"]["trigger_id"] == "t"
    ]
    assert len(fired) == 2


async def test_perkey_cooldown_does_not_consume_a_suppressed_key(tmp_path):
    await Runtime(tmp_path / "run").run(perkey_cooldown_topo)
    fired = [
        e
        for e in read_record(tmp_path / "run")
        if e["kind"] == "substrate.TriggerFired" and e["payload"]["trigger_id"] == "t"
    ]
    keys = sorted(e["payload"]["firing_key"] for e in fired)
    assert keys == [1, 2, 9]


async def test_oversized_resolved_input_uses_top_level_blob_field(tmp_path):
    await Runtime(tmp_path / "run").run(big_resolved_topo)
    tf = [
        e
        for e in read_record(tmp_path / "run")
        if e["kind"] == "substrate.TriggerFired" and e["payload"]["trigger_id"] == "t"
    ]
    assert len(tf) == 1
    payload = tf[0]["payload"]
    assert "input_blob" in payload
    assert "resolved_input" not in payload
    assert "$blob" not in payload
    assert payload["input_blob"]["$blob"].startswith("sha256:")
    assert payload["input_blob"]["bytes"] > BLOB_THRESHOLD_BYTES
    assert payload["input_sha256"].startswith("sha256:")
