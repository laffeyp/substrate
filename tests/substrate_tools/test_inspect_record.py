# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the inspect_record tool: its formats, filters, signed cursors and token cap."""

from __future__ import annotations

import asyncio
import os
import re
import shutil
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

import pytest
from msgspec import Struct

from substrate import Initial, Producer, Topology, read_record
from substrate.testing_support.tool_arguments import run_decoded
from substrate_tools.record_tools import (
    cap_tokens,
    make_inspect_record,
    sign_cursor,
    verify_cursor,
)
from substrate_tools.tool import Tool

ROOMY = 1_000_000
NARROW = 200


class Verdict(Struct, frozen=True):
    number: int
    reasoning: str


async def _verdicts(_input: object) -> AsyncIterator[Verdict]:
    for number in range(40):
        yield Verdict(number=number, reasoning=f"reasoning for verdict {number}, kept long enough")


@pytest.fixture(scope="module")
def record(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("inspected") / "record"
    judge = Producer(_verdicts, (Verdict,))
    asyncio.run(Topology(producers=(judge,), initial=(Initial(judge, None),)).run(root))
    return root


def _ask(tool: Tool, **asked: object) -> dict[str, Any]:
    return run_decoded(tool, [asked])


def _seqs(page: dict[str, Any]) -> list[int]:
    return [envelope["seq"] for envelope in page["events"]]


def _pages(tool: Tool, first: dict[str, Any], **asked: object) -> list[dict[str, Any]]:
    pages = [first]
    while pages[-1]["has_more"]:
        pages.append(_ask(tool, continue_from=pages[-1]["cursor"], **asked))
    return pages


def test_a_summary_counts_the_events_by_kind(record: Path) -> None:
    summary = _ask(make_inspect_record(), record=str(record))

    assert summary["format"] == "summary"
    assert summary["total_events"] == len(list(read_record(record)))
    assert summary["application_events"] == {"Verdict": 40}


def test_events_are_filtered_by_kind(record: Path) -> None:
    page = _ask(
        make_inspect_record(), record=str(record), format="events", filter={"kinds": ["Verdict"]}
    )

    assert page["format"] == "events"
    assert {envelope["kind"] for envelope in page["events"]} == {"Verdict"}


def test_events_are_filtered_by_a_range_of_seqs(record: Path) -> None:
    tool = make_inspect_record(driver_context_tokens=ROOMY)

    first = _ask(tool, record=str(record), format="events", filter={"seq_range": [2, 5]})

    assert [seq for page in _pages(tool, first) for seq in _seqs(page)] == [2, 3, 4, 5]


def test_a_second_page_holds_no_event_of_the_first(record: Path) -> None:
    tool = make_inspect_record(driver_context_tokens=NARROW)

    first = _ask(tool, record=str(record), format="events")
    second = _ask(tool, record=str(record), continue_from=first["cursor"], format="events")

    assert first["has_more"]
    assert second["format"] == "events"
    assert set(_seqs(first)).isdisjoint(_seqs(second))


def test_a_cursor_that_was_changed_is_refused(record: Path) -> None:
    with pytest.raises(ValueError, match=r"^inspect_record: invalid cursor$"):
        _ask(make_inspect_record(), record=str(record), continue_from="not-a-valid-cursor")


def test_a_cursor_signed_with_another_key_is_refused(record: Path) -> None:
    signer = make_inspect_record(hmac_key=b"a" * 32, driver_context_tokens=NARROW)
    first = _ask(signer, record=str(record), format="events", limit=2)

    with pytest.raises(ValueError, match=r"^inspect_record: invalid cursor$"):
        _ask(make_inspect_record(hmac_key=b"b" * 32), continue_from=first["cursor"])


def test_every_page_keeps_the_range_of_times(record: Path) -> None:
    envelopes = list(read_record(record, resolve_blobs=True))
    low, high = float(envelopes[5]["t"]), float(envelopes[20]["t"])
    tool = make_inspect_record(driver_context_tokens=ROOMY)

    first = _ask(
        tool, record=str(record), format="events", filter={"time_range": [low, high]}, limit=4
    )

    assert [seq for page in _pages(tool, first, limit=4) for seq in _seqs(page)] == [
        envelope["seq"] for envelope in envelopes if low <= float(envelope["t"]) <= high
    ]


def test_a_range_of_times_that_holds_nan_leaves_no_event_out(record: Path) -> None:
    tool = make_inspect_record()
    nan = float("nan")

    every = _ask(tool, record=str(record), format="events")
    kept = _ask(tool, record=str(record), format="events", filter={"time_range": [nan, nan]})

    assert kept["events"] == every["events"]


def test_a_cursor_alone_goes_on_with_the_same_read(record: Path) -> None:
    tool = make_inspect_record(driver_context_tokens=ROOMY)

    pages = _pages(tool, _ask(tool, record=str(record), format="events", limit=4))

    assert {page["format"] for page in pages} == {"events"}
    assert max(len(page["events"]) for page in pages) <= 4
    assert [seq for page in pages for seq in _seqs(page)] == [
        envelope["seq"] for envelope in read_record(record)
    ]


def test_the_schema_lets_a_call_carry_only_a_cursor() -> None:
    schema = make_inspect_record().schema

    assert schema is not None
    assert "record" not in schema.get("required", [])


def test_a_run_graph_lists_the_instances_of_the_run(record: Path) -> None:
    graph = _ask(make_inspect_record(), record=str(record), format="run_graph")

    assert (graph["format"], graph["status"]) == ("run_graph", "finalised")
    (instance,) = graph["producers"]
    assert (instance["kind"], instance["status"]) == ("verdicts", "completed")
    assert instance["instance"]
    assert instance["fired_seq"] < instance["started_seq"] < instance["ended_seq"]
    assert instance["emitted"] == ["Verdict"] * 40


def test_a_narration_over_the_cap_is_cut_and_says_how_to_go_on(record: Path) -> None:
    cut = _ask(
        make_inspect_record(driver_context_tokens=NARROW), record=str(record), format="narrate"
    )

    assert cut["format"] == "narrate"
    assert cut["text"].startswith("NarrationLine(seq=0,")
    assert len(cut["text"]) == cap_tokens(NARROW) * 4
    assert cut["has_more"] is True
    assert "seq_range" in cut["note"]


@pytest.mark.parametrize(
    ("context_tokens", "cap"), [(None, 1024), (0, 1024), (200, 50), (4096, 1024), (100_000, 1024)]
)
def test_the_cap_is_a_quarter_of_the_context_and_1024_at_the_most(
    context_tokens: int | None, cap: int
) -> None:
    assert cap_tokens(context_tokens) == cap


def test_a_signed_cursor_is_read_back_with_its_key_alone() -> None:
    key = b"test-key-32-bytes-long-padding__"
    payload = {"record": "/records/r", "next_seq": 42, "kinds": ["Verdict"]}

    cursor = sign_cursor(payload, key)

    assert verify_cursor(cursor, key) == payload
    assert verify_cursor(cursor, b"wrong-key-32-bytes-long-padding_") is None
    assert verify_cursor(cursor[:-4] + "XXXX", key) is None


def test_a_cursor_is_read_back_whatever_bytes_its_signature_has() -> None:
    payload = {"record": "/records/r", "next_seq": 7, "kinds": ["Verdict", "Beat"]}

    for key in (os.urandom(32) for _ in range(200)):
        assert verify_cursor(sign_cursor(payload, key), key) == payload


def test_the_schema_names_every_format() -> None:
    schema = make_inspect_record().schema

    assert schema is not None
    assert schema["properties"]["format"]["enum"] == [
        "summary",
        "narrate",
        "events",
        "first_divergence",
        "run_graph",
    ]


def test_a_call_without_a_record_is_refused() -> None:
    with pytest.raises(ValueError, match=r"^inspect_record: missing required argument 'record'$"):
        _ask(make_inspect_record())


def test_an_unknown_format_is_refused(record: Path) -> None:
    with pytest.raises(ValueError, match=r"^inspect_record: unknown format 'bogus'$"):
        _ask(make_inspect_record(), record=str(record), format="bogus")


def test_a_divergence_needs_a_record_to_compare_with(record: Path) -> None:
    with pytest.raises(
        ValueError,
        match=r"^inspect_record: format='first_divergence' requires `compare_record`$",
    ):
        _ask(make_inspect_record(), record=str(record), format="first_divergence")


def test_a_record_does_not_diverge_from_itself(record: Path) -> None:
    compared = _ask(
        make_inspect_record(),
        record=str(record),
        format="first_divergence",
        compare_record=str(record),
    )

    assert compared == {"format": "first_divergence", "diverged": False}


@pytest.mark.parametrize("format", ["summary", "narrate", "events", "run_graph"])
@pytest.mark.parametrize("folder", ["nope", "."])
def test_a_folder_without_a_record_is_an_error_in_every_format(
    tmp_path: Path, folder: str, format: str
) -> None:
    with pytest.raises(ValueError, match="no record at"):
        _ask(make_inspect_record(), record=str(tmp_path / folder), format=format)


def _refusal_of(path: Path) -> str:
    with pytest.raises(ValueError, match=re.escape(f"no record at {path}")) as refused:
        _ask(make_inspect_record(), record=str(path))
    return str(refused.value)


def test_a_folder_that_holds_one_record_names_it(tmp_path: Path, record: Path) -> None:
    seeded = shutil.copytree(record, tmp_path / "seeded")
    (tmp_path / "workspace").mkdir()

    assert _refusal_of(tmp_path) == (
        f"inspect_record: no record at {tmp_path}; it holds one record. To read it, call"
        f" inspect_record again with record={str(seeded)!r}"
    )


def test_a_path_that_is_not_there_names_the_record_nearest_to_it(
    tmp_path: Path, record: Path
) -> None:
    seeded = shutil.copytree(record, tmp_path / "seeded")

    assert _refusal_of(tmp_path / "seede" / "x").endswith(
        f"the nearest folder that exists, {tmp_path}, holds one record. To read it, call"
        f" inspect_record again with record={str(seeded)!r}"
    )


def test_a_folder_that_holds_two_records_names_both(tmp_path: Path, record: Path) -> None:
    first = shutil.copytree(record, tmp_path / "first")
    second = shutil.copytree(record, tmp_path / "second")

    assert _refusal_of(tmp_path).endswith(
        f"; it holds 2 records: {first}, {second}. Call inspect_record again"
        " with record set to the one you meant"
    )


def test_a_folder_that_holds_no_record_is_only_named(tmp_path: Path) -> None:
    assert _refusal_of(tmp_path) == f"inspect_record: no record at {tmp_path}"
