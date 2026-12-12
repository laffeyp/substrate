# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 227 — inspect_record: five formats, five filters, HMAC cursor,
token-budget cap.

Uses a committed CI record (session or code_review) as the fixture — a
real substrate record with a known envelope shape, so filter and
progressive-disclosure assertions run against real data.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from substrate import topologies as bundled
from substrate.kernel.log.record_reader import read_record
from substrate.agents.tools.record_tools import (
    cap_tokens,
    make_inspect_record,
    sign_cursor,
    verify_cursor,
)
from substrate.agents.testing.tool_arguments import run_decoded


@pytest.fixture(scope="module")
def record() -> Path:
    """The code_review CI record — real envelopes, real seq range."""
    root = bundled.record_path("code_review")
    if not root.exists():
        pytest.skip(f"CI record for code_review not on disk at {root}")
    return root


def test_summary_returns_counts_shape(record: Path) -> None:
    tool = make_inspect_record()
    out = run_decoded(tool, [{"record": str(record)}])
    assert out["format"] == "summary"
    assert isinstance(out["total_events"], int) and out["total_events"] > 0
    assert isinstance(out["application_events"], dict)


def test_events_filtered_by_kinds(record: Path) -> None:
    tool = make_inspect_record()
    out = run_decoded(
        tool, [{"record": str(record), "format": "events", "filter": {"kinds": ["Verdict"]}}]
    )
    assert out["format"] == "events"
    for envelope in out["events"]:
        assert envelope["kind"] == "Verdict"


def test_events_filtered_by_seq_range(record: Path) -> None:
    tool = make_inspect_record()
    out = run_decoded(
        tool,
        [
            {
                "record": str(record),
                "format": "events",
                "filter": {"seq_range": [0, 5]},
            }
        ],
    )
    for envelope in out["events"]:
        seq = int(envelope["seq"])
        assert 0 <= seq <= 5


def test_events_pagination_with_hmac_cursor(record: Path) -> None:
    """Force overflow with a low context-tokens setting so the cap
    triggers cursor pagination, then follow the cursor to the next
    page. Cap = min(1024, 0.25 * 200) = 50 tokens, small enough to
    fit only a couple envelopes per page."""
    tool = make_inspect_record(driver_context_tokens=200)
    first = run_decoded(tool, [{"record": str(record), "format": "events"}])
    if not first.get("has_more"):
        pytest.skip("record too small to exercise cursor pagination at this cap")
    cursor = first["cursor"]
    second = run_decoded(
        tool, [{"record": str(record), "continue_from": cursor, "format": "events"}]
    )
    assert second["format"] == "events"
    first_seqs = {env["seq"] for env in first["events"]}
    second_seqs = {env["seq"] for env in second["events"]}
    assert first_seqs.isdisjoint(second_seqs), "cursor returned overlapping events"


def test_tampered_cursor_raises(record: Path) -> None:
    tool = make_inspect_record()
    with pytest.raises(ValueError, match=r"^inspect_record: invalid cursor$"):
        run_decoded(
            tool,
            [{"record": str(record), "continue_from": "not-a-valid-cursor", "format": "events"}],
        )


def test_cursor_signed_with_another_key_raises(record: Path) -> None:
    other = make_inspect_record(hmac_key=b"b" * 32)
    first = run_decoded(
        make_inspect_record(hmac_key=b"a" * 32, driver_context_tokens=200),
        [{"record": str(record), "format": "events", "limit": 2}],
    )
    with pytest.raises(ValueError, match=r"^inspect_record: invalid cursor$"):
        run_decoded(other, [{"continue_from": first["cursor"], "format": "events"}])


def test_paging_keeps_time_range(record: Path) -> None:
    envelopes = list(read_record(record, resolve_blobs=True))
    low, high = float(envelopes[5]["t"]), float(envelopes[20]["t"])
    expected = [env["seq"] for env in envelopes if low <= float(env["t"]) <= high]
    tool = make_inspect_record(driver_context_tokens=1_000_000)
    page = run_decoded(
        tool,
        [
            {
                "record": str(record),
                "format": "events",
                "filter": {"time_range": [low, high]},
                "limit": 4,
            }
        ],
    )
    seqs = [env["seq"] for env in page["events"]]
    while page["has_more"]:
        page = run_decoded(
            tool, [{"continue_from": page["cursor"], "format": "events", "limit": 4}]
        )
        seqs += [env["seq"] for env in page["events"]]
    assert seqs == expected


def test_a_cursor_alone_pages_the_same_read(record: Path) -> None:
    expected = [env["seq"] for env in read_record(record, resolve_blobs=True)]
    tool = make_inspect_record(driver_context_tokens=1_000_000)
    page = run_decoded(tool, [{"record": str(record), "format": "events", "limit": 4}])
    largest = len(page["events"])
    seqs = [env["seq"] for env in page["events"]]
    while page["has_more"]:
        page = run_decoded(tool, [{"continue_from": page["cursor"]}])
        assert page["format"] == "events"
        largest = max(largest, len(page["events"]))
        seqs += [env["seq"] for env in page["events"]]
    assert seqs == expected
    assert largest <= 4


def test_the_schema_lets_a_call_carry_only_a_cursor() -> None:
    schema = make_inspect_record().schema
    assert schema is not None
    assert "record" not in schema.get("required", [])


def test_run_graph_format_returns_instances(record: Path) -> None:
    tool = make_inspect_record()
    out = run_decoded(tool, [{"record": str(record), "format": "run_graph"}])
    assert out["format"] == "run_graph"
    assert out["status"] in ("finalised", "failed", "paused", "incomplete")
    assert isinstance(out["producers"], list)
    if out["producers"]:
        first_producer = out["producers"][0]
        for key in ("kind", "instance", "status", "fired_seq"):
            assert key in first_producer


def test_narrate_format_returns_text(record: Path) -> None:
    tool = make_inspect_record()
    out = run_decoded(tool, [{"record": str(record), "format": "narrate"}])
    assert out["format"] == "narrate"
    assert isinstance(out["text"], str)


def testcap_tokens_scales_with_driver_context() -> None:
    """Cap = min(1024, 0.25 * driver_context_tokens). At 200 tokens
    context, cap = 50. At 100_000, cap = 1024 (ceiling)."""
    assert cap_tokens(None) == 1024
    assert cap_tokens(200) == 50
    assert cap_tokens(4096) == 1024
    assert cap_tokens(100_000) == 1024


def test_hmac_sign_and_verify_roundtrip() -> None:
    """Locally test the HMAC cursor helpers — the tool body's pagination
    already exercises them but this test isolates the primitive."""
    key = b"test-key-32-bytes-long-padding__"
    payload = {"record": "/tmp/r", "next_seq": 42, "kinds": ["Verdict"]}
    cursor = sign_cursor(payload, key)
    assert verify_cursor(cursor, key) == payload
    # Wrong key returns None.
    assert verify_cursor(cursor, b"wrong-key-32-bytes-long-padding_") is None
    # Tampered payload returns None.
    tampered = cursor[:-4] + "XXXX"
    assert verify_cursor(tampered, key) is None


def test_hmac_cursor_survives_signatures_containing_delimiter_bytes() -> None:
    """Sprint 242 regression pin. HMAC-SHA256 is 32 raw bytes; ~12% of cursors
    have at least one 0x2E (`.`) byte in the signature. Pre-fix encoding split
    on `.` and cut the signature short, dropping ~1 in 8 cursors as "invalid."
    Post-fix uses a fixed-width 32-byte prefix. 200 round-trips cover the
    probability space enough that a regression would surface loudly.
    """
    import os as _os

    for _ in range(200):
        key = _os.urandom(32)
        payload = {
            "record": f"/tmp/{_os.urandom(4).hex()}",
            "next_seq": int.from_bytes(_os.urandom(2), "big"),
            "kinds": ["Verdict", "Beat"],
        }
        cursor = sign_cursor(payload, key)
        assert verify_cursor(cursor, key) == payload


def test_inspect_record_schema_declares_all_formats() -> None:
    tool = make_inspect_record()
    formats = tool.schema["properties"]["format"]["enum"]
    assert set(formats) == {"summary", "narrate", "events", "first_divergence", "run_graph"}


def test_inspect_record_missing_record_raises_typed_valueerror() -> None:
    """Drift-grooming 2026-09-02: `record` is required by the schema.
    Prior to the fix, `payload["record"]` raised a bare KeyError; the
    tool_loop layer wrapped that as ToolResult(ok=False, error="'record'")
    giving the model no tool context. Now typed."""
    tool = make_inspect_record()
    with pytest.raises(ValueError, match=r"inspect_record: missing required argument 'record'"):
        run_decoded(tool, [{}])


def test_inspect_record_unknown_format_raises_typed_valueerror(record: Path) -> None:
    tool = make_inspect_record()
    with pytest.raises(ValueError, match=r"inspect_record: unknown format 'bogus'"):
        run_decoded(tool, [{"record": str(record), "format": "bogus"}])


def test_inspect_record_first_divergence_missing_compare_raises(record: Path) -> None:
    tool = make_inspect_record()
    with pytest.raises(
        ValueError,
        match=r"inspect_record: format='first_divergence' requires `compare_record`",
    ):
        run_decoded(tool, [{"record": str(record), "format": "first_divergence"}])


@pytest.mark.parametrize("fmt", ["summary", "narrate", "events", "run_graph"])
def test_missing_record_is_an_error_not_an_empty_record(tmp_path: Path, fmt: str) -> None:
    # UI sprint 099: a realmodel run mistyped the record path; the tool answered
    # ok with total_events=0 and finalised=False, and the model reported a finished
    # record as unfinished.
    tool = make_inspect_record()
    for path in (tmp_path / "nope", tmp_path):
        with pytest.raises(ValueError, match="no record at"):
            run_decoded(tool, [{"record": str(path), "format": fmt}])


def test_a_missing_record_names_the_records_near_it(tmp_path: Path, record: Path) -> None:
    """K341: the error for a path with no record names the records under it, or under the nearest
    folder that exists, and the call that reads one, so a model that dropped part of a long path has
    its next move (K340-Q-1)."""
    import shutil

    shutil.copytree(record, tmp_path / "seeded")
    (tmp_path / "workspace").mkdir()
    tool = make_inspect_record()
    with pytest.raises(ValueError) as under:
        run_decoded(tool, [{"record": str(tmp_path)}])
    seeded = str(tmp_path / "seeded")
    assert str(under.value) == (
        f"inspect_record: no record at {tmp_path}; it holds one record. To read it, call"
        f" inspect_record again with record={seeded!r}"
    )
    with pytest.raises(ValueError) as above:
        run_decoded(tool, [{"record": str(tmp_path / "seede" / "x")}])
    assert str(above.value).endswith(
        f"the nearest folder that exists, {tmp_path}, holds one record. To read it, call"
        f" inspect_record again with record={seeded!r}"
    )
    shutil.copytree(record, tmp_path / "second")
    with pytest.raises(ValueError) as two:
        run_decoded(tool, [{"record": str(tmp_path)}])
    assert str(two.value).endswith(
        f"; it holds 2 records: {tmp_path / 'second'}, {seeded}. Call inspect_record again"
        " with record set to the one you meant"
    )
    with pytest.raises(ValueError) as none:
        run_decoded(tool, [{"record": str(tmp_path / "workspace")}])
    assert str(none.value) == f"inspect_record: no record at {tmp_path / 'workspace'}"
