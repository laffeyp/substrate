# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

import pytest

from substrate.kernel.constants import BLOB_THRESHOLD_BYTES
from substrate.kernel.errors import BusLockedError
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from tests.kernel.robustness_topologies import (
    big_resolved_topo,
    cooldown_topo,
    cooldown_two_topo,
    count_to_three_ok,
    perkey_cooldown_topo,
)


# ── persistent-bus locking (technical §11) ─────────────────────────────────────
async def test_persistent_lock_blocks_a_second_runtime(tmp_path):
    root = tmp_path / "persist"
    # acquire the lock manually to simulate a live holder, then a persistent Runtime
    # against the same root must fail fast.
    import time as _time

    from substrate.kernel.log import locking

    fd = locking.acquire_lock(root, start_time=_time.time())
    try:
        with pytest.raises(BusLockedError):
            await Runtime(root, persistent=True).run(count_to_three_ok)
    finally:
        locking.release_lock(fd)


async def test_persistent_run_acquires_and_releases(tmp_path):
    # a persistent run completes and releases the lock, so a second run can acquire it.
    root = tmp_path / "persist2"
    r1 = await Runtime(root, persistent=True).run(count_to_three_ok)
    assert r1.status == "finalised"
    # second run on the same root now succeeds (lock was released)
    r2 = await Runtime(root, persistent=True).run(count_to_three_ok)
    assert r2.status == "finalised"


# ── trigger-level logical cooldown (technical §10) ─────────────────────────────


async def test_trigger_logical_cooldown_suppresses_rapid_refire(tmp_path):
    await Runtime(tmp_path / "run").run(cooldown_topo)
    fired = [e for e in read_record(tmp_path / "run") if e["kind"] == "substrate.TriggerFired"]
    # one for the initial src, one for the single non-cooled-down firing of trigger t
    t_fired = [e for e in fired if e["payload"]["trigger_id"] == "t"]
    assert len(t_fired) == 1


async def test_logical_cooldown_counts_subscription_matched_appends(tmp_path):
    # the cooldown window is measured in matching appends, NOT raw bus seq: 4 matches with
    # Logical(2) -> firings at matches 1 and 3.
    await Runtime(tmp_path / "run").run(cooldown_two_topo)
    fired = [
        e
        for e in read_record(tmp_path / "run")
        if e["kind"] == "substrate.TriggerFired" and e["payload"]["trigger_id"] == "t"
    ]
    assert len(fired) == 2


# ── PerKey + cooldown: the cooldown must NOT consume a PerKey key it then suppresses ──


async def test_perkey_cooldown_does_not_consume_a_suppressed_key(tmp_path):
    # regression: PerKey.admit consumes the key; if the cooldown gate ran AFTER admit and
    # suppressed that cycle, the key would be consumed-but-never-fired (silent data loss),
    # and a later post-cooldown occurrence of the same key would wrongly dedupe. The fix
    # gates the cooldown BEFORE admit, so a suppressed cycle never consumes the key.
    await Runtime(tmp_path / "run").run(perkey_cooldown_topo)
    fired = [
        e
        for e in read_record(tmp_path / "run")
        if e["kind"] == "substrate.TriggerFired" and e["payload"]["trigger_id"] == "t"
    ]
    keys = sorted(e["payload"]["firing_key"] for e in fired)
    assert keys == [1, 2, 9]  # all three distinct keys fired; key 2 was NOT lost


# ── oversized resolved input -> input_blob field, not inside resolved_input (D-5) ──--


async def test_oversized_resolved_input_uses_top_level_blob_field(tmp_path):
    await Runtime(tmp_path / "run").run(big_resolved_topo)
    tf = [
        e
        for e in read_record(tmp_path / "run")
        if e["kind"] == "substrate.TriggerFired" and e["payload"]["trigger_id"] == "t"
    ]
    assert len(tf) == 1
    payload = tf[0]["payload"]
    # exactly one of resolved_input | input_blob present (D-5; input_blob avoids the
    # $blob/$blob field-key collision — P-TRIGGERFIRED-INPUT-BLOB)
    assert "input_blob" in payload
    assert "resolved_input" not in payload
    assert "$blob" not in payload  # not the overloaded sentinel name
    assert payload["input_blob"]["$blob"].startswith("sha256:")
    assert payload["input_blob"]["bytes"] > BLOB_THRESHOLD_BYTES
    # input_sha256 is always present, hashing the original canonical bytes
    assert payload["input_sha256"].startswith("sha256:")
