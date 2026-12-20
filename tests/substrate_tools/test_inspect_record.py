# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the inspect_record tool: its formats, filters, signed cursors and token cap."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from msgspec import Struct

from substrate.record.record_reader import read_record
from substrate.producer.definition import Producer
from substrate.runtime.execution import Runtime
from substrate.termination.policy import quiescence
from substrate.topology.definition import Initial, Topology
from substrate_tools.record_tools import (
    cap_tokens,
    make_inspect_record,
    sign_cursor,
    verify_cursor,
)
from substrate.testing_support.tool_arguments import run_decoded


class Verdict(Struct, frozen=True):
    number: int
    reasoning: str


async def _verdicts(_input: object) -> AsyncIterator[Verdict]:
    for number in range(40):
        yield Verdict(number=number, reasoning=f"reasoning for verdict {number}, kept long enough")


_verdict_producer = Producer(_verdicts, (Verdict,))
_verdict_topology = Topology(
    producers=(_verdict_producer,),
    initial=(Initial(_verdict_producer, input=None),),
    termination=quiescence(),
)


@pytest.fixture(scope="module")
def record(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("inspected") / "record"
    asyncio.run(Runtime(root).run(_verdict_topology))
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
    assert out["events"]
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
    assert out["events"]
    for envelope in out["events"]:
        seq = int(envelope["seq"])
        assert 0 <= seq <= 5


def test_events_pagination_with_hmac_cursor(record: Path) -> None:
    tool = make_inspect_record(driver_context_tokens=200)
    first = run_decoded(tool, [{"record": str(record), "format": "events"}])
    assert first["has_more"]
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
    assert out["producers"]
    first_producer = out["producers"][0]
    for key in ("kind", "instance", "status", "fired_seq"):
        assert key in first_producer


def test_narrate_format_returns_text(record: Path) -> None:
    tool = make_inspect_record()
    out = run_decoded(tool, [{"record": str(record), "format": "narrate"}])
    assert out["format"] == "narrate"
    assert isinstance(out["text"], str)


def testcap_tokens_scales_with_driver_context() -> None:
    assert cap_tokens(None) == 1024
    assert cap_tokens(200) == 50
    assert cap_tokens(4096) == 1024
    assert cap_tokens(100_000) == 1024


def test_hmac_sign_and_verify_roundtrip() -> None:
    key = b"test-key-32-bytes-long-padding__"
    payload = {"record": "/tmp/r", "next_seq": 42, "kinds": ["Verdict"]}
    cursor = sign_cursor(payload, key)
    assert verify_cursor(cursor, key) == payload
    assert verify_cursor(cursor, b"wrong-key-32-bytes-long-padding_") is None
    tampered = cursor[:-4] + "XXXX"
    assert verify_cursor(tampered, key) is None


def test_hmac_cursor_survives_signatures_containing_delimiter_bytes() -> None:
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
    tool = make_inspect_record()
    for path in (tmp_path / "nope", tmp_path):
        with pytest.raises(ValueError, match="no record at"):
            run_decoded(tool, [{"record": str(path), "format": fmt}])


def test_a_missing_record_names_the_records_near_it(tmp_path: Path, record: Path) -> None:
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


def test_a_range_of_times_that_holds_nan_leaves_no_event_out(record: Path) -> None:
    tool = make_inspect_record()
    nan = float("nan")

    every = run_decoded(tool, [{"record": str(record), "format": "events"}])
    kept = run_decoded(
        tool, [{"record": str(record), "format": "events", "filter": {"time_range": [nan, nan]}}]
    )

    assert kept["events"] == every["events"]
