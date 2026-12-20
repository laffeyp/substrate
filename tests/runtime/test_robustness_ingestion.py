# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a bad value is logged and an oversized one stored as a blob, with no crash."""

import math

import pytest
from msgspec import Struct

from substrate.encoding import EncodingFailure, safe_raw, try_canonical
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES
from substrate.runtime.execution import Runtime
from substrate.testing_support.assertions import assert_event, assert_no_event
from substrate.topology.topology import Initial, Topology
from tests.runtime.robustness_topologies import (
    bad_initial_input_topo,
    bad_int_topo,
    bad_perkey_topo,
    bad_resolved_input_topo,
    big_topo,
)


def test_try_canonical_ok_round_trip():
    sc = try_canonical({"a": 1, "b": [2, 3]})
    assert sc.ok
    assert sc.builtins == {"a": 1, "b": [2, 3]}
    assert sc.hash.startswith("sha256:")
    assert sc.nbytes == len(sc.raw_bytes)


def test_try_canonical_out_of_range_int_is_not_ok():
    sc = try_canonical({"big": 2**60})
    assert not sc.ok
    assert sc.reason is EncodingFailure.NOT_CANONICAL
    assert sc.at_path == "$.big"
    assert isinstance(sc.raw["big"], str)
    assert try_canonical(sc.raw).ok


def test_try_canonical_nonfinite_float_is_not_ok():
    sc = try_canonical({"x": math.inf})
    assert not sc.ok
    assert sc.reason is EncodingFailure.NOT_CANONICAL
    assert try_canonical(sc.raw).ok


def test_try_canonical_of_a_value_msgspec_cannot_encode_is_not_ok():
    sc = try_canonical(object())
    assert not sc.ok
    assert sc.reason is EncodingFailure.NOT_ENCODABLE
    assert try_canonical(sc.raw).ok


def test_an_encoding_failure_reads_as_the_string_a_record_holds():
    assert [str(failure) for failure in EncodingFailure] == ["unknown_kind", "non_canonical_value"]


def test_safe_raw_never_reintroduces_a_crashing_value():
    rendered = safe_raw({"n": 2**60, "ok": "yes"})
    assert try_canonical(rendered).ok
    assert isinstance(rendered["n"], str)


async def test_emission_non_canonical_value_is_logged_not_crashed(tmp_path):
    result = await Runtime(tmp_path / "run").run(bad_int_topo)
    assert result.status == "finalised"
    inv = assert_event(
        tmp_path / "run", "substrate.ProducerEmittedInvalidEvent", reason="non_canonical_value"
    )
    assert inv["payload"]["at_path"] == "$.big"
    assert isinstance(inv["payload"]["raw_payload"]["big"], str)


class Answer(Struct, frozen=True):
    content: str | dict[str, int]


@pytest.mark.parametrize(
    ("content", "recorded"),
    [({"a\ud800": 1}, {"a\\ud800": 1}), ("a\ud800", "a\\ud800")],
    ids=["key", "value"],
)
async def test_a_lone_surrogate_is_refused_and_the_run_goes_on(tmp_path, content, recorded):
    async def answer(_):
        yield Answer(content=content)
        yield Answer(content="whole")

    producer = Producer(answer, (Answer,))
    topology = Topology(producers=(producer,), initial=(Initial(producer, None),))

    result = await topology.run(tmp_path)

    refused = assert_event(
        tmp_path, "substrate.ProducerEmittedInvalidEvent", reason="non_canonical_value"
    )
    assert refused["payload"]["at_path"] == "$.content"
    assert refused["payload"]["raw_payload"] == {"content": recorded}
    assert_event(tmp_path, "Answer", content="whole")
    assert result.status == "finalised"


async def test_non_canonical_resolved_input_becomes_input_build_failed(tmp_path):
    await Runtime(tmp_path / "run").run(bad_resolved_input_topo)
    assert_event(tmp_path / "run", "substrate.InputBuildFailed", trigger_id="t")
    starts = [
        e
        for e in read_record(tmp_path / "run")
        if e["kind"] == "substrate.ProducerStarted" and e["payload"]["producer"]["kind"] == "c"
    ]
    assert starts == []


async def test_non_canonical_initial_input_becomes_input_build_failed(tmp_path):
    result = await Runtime(tmp_path / "run").run(bad_initial_input_topo)
    assert_event(tmp_path / "run", "substrate.InputBuildFailed", trigger_id="__initial__")
    assert_no_event(tmp_path / "run", "substrate.ProducerStarted")
    assert result.status in ("finalised", "failed")


async def test_non_canonical_perkey_firing_key_does_not_crash(tmp_path):
    result = await Runtime(tmp_path / "run").run(bad_perkey_topo)
    assert result.status == "finalised"
    assert_event(tmp_path / "run", "substrate.InputBuildFailed", trigger_id="t")


async def test_oversized_payload_is_blob_offloaded(tmp_path):
    result = await Runtime(tmp_path / "run").run(big_topo)
    assert result.status == "finalised"
    big = next(e for e in read_record(tmp_path / "run") if e["kind"] == "Big")
    assert set(big["payload"].keys()) == {"$blob", "bytes"}
    assert big["payload"]["$blob"].startswith("sha256:")
    assert big["payload"]["bytes"] > BLOB_THRESHOLD_BYTES
    blobs = list((tmp_path / "run" / "blobs" / "sha256").rglob("*"))
    assert any(p.is_file() for p in blobs)
