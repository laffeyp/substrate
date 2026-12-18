# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a lifecycle frame newer than the reader raises `UnsupportedFrameVersion`."""

from typing import Any

import msgspec
import pytest

import substrate
from substrate.event.kinds import LIFECYCLE_SCHEMA_VERSION, RUN_STARTED
from substrate.exceptions import SubstrateError
from substrate.record.exceptions import UnsupportedFrameVersion
from substrate.runtime.lifecycle_events import TopologyManifest
from substrate.runtime.lifecycle_events import RunStarted
from substrate.record.read_model import Record


def _frame(kind: str, schema: str, payload: Any, seq: int = 0) -> dict[str, Any]:
    return {
        "seq": seq,
        "kind": kind,
        "schema": schema,
        "producer": None,
        "t": 0.0,
        "payload": payload,
    }


_RUN_STARTED = {
    "run_id": "r1",
    "topology": {
        "producer_kinds": [],
        "triggers": [],
        "routes": [],
        "views": [],
        "policies": [],
        "exports": {},
    },
    "baseline": None,
    "config": {},
}


def test_a_newer_frame_raises_the_typed_error_naming_kind_and_version():
    newer = LIFECYCLE_SCHEMA_VERSION + 1
    record = Record.of([_frame(RUN_STARTED, f"{RUN_STARTED}@{newer}", _RUN_STARTED)])
    with pytest.raises(UnsupportedFrameVersion) as info:
        list(record.events())
    assert not isinstance(info.value, msgspec.ValidationError)
    assert isinstance(info.value, SubstrateError)
    assert (info.value.kind, info.value.version) == (RUN_STARTED, newer)
    assert "RunStarted" in str(info.value) and f"@{newer}" in str(info.value)


def test_a_newer_frame_raises_even_when_its_payload_would_also_fail_validation():
    record = Record.of([_frame(RUN_STARTED, f"{RUN_STARTED}@2", {"run": "r1"})])
    with pytest.raises(UnsupportedFrameVersion):
        list(record.events())


def test_the_error_is_public_on_the_api():
    assert substrate.UnsupportedFrameVersion is UnsupportedFrameVersion
    assert "UnsupportedFrameVersion" in substrate.__all__


def test_a_supported_version_frame_decodes_to_its_struct():
    record = Record.of(
        [_frame(RUN_STARTED, f"{RUN_STARTED}@{LIFECYCLE_SCHEMA_VERSION}", _RUN_STARTED)]
    )
    (event,) = record.events()
    assert event.payload == RunStarted(
        run_id="r1",
        topology=TopologyManifest(
            producer_kinds=[], triggers=[], routes=[], views=[], policies=[], exports={}
        ),
        baseline=None,
        config={},
    )


def test_an_older_shape_decodes_through_the_struct_default():
    record = Record.of([_frame(RUN_STARTED, f"{RUN_STARTED}@1", _RUN_STARTED)])
    (event,) = record.events()
    assert isinstance(event.payload, RunStarted)
    assert event.payload.name is msgspec.UNSET


def test_an_application_kind_is_never_version_checked():
    record = Record.of([_frame("app.Thing", "app.Thing@9", {"x": 1})])
    (event,) = record.events()
    assert event.payload == {"x": 1}
