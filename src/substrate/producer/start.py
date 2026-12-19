# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The start of one Producer instance: the event that records it and the input its body gets."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import msgspec
from msgspec import UNSET, Struct
from ulid import ULID

from ..encoding import SafeCanonical, try_canonical
from ..event import ProducerRef
from ..event.lifecycle import TriggerFired
from ..exceptions import InputTypeError
from ..record.inputs import check_input

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter

_CANONICAL_NONE = try_canonical(None)


@dataclass(frozen=True)
class ProducerStart:
    fired: TriggerFired
    input: object
    parent: str | None = None

    @property
    def producer(self) -> ProducerRef:
        return ProducerRef(
            kind=self.fired.factory, instance=self.fired.instance, parent=self.parent
        )


def prepare_start(
    record: RecordWriter,
    kind: str,
    given: object,
    *,
    trigger_id: str,
    firing_key: object,
    parent: str | None = None,
) -> ProducerStart:
    canonical = _canonical_input(given)
    stub = record.offload(canonical)
    fired = TriggerFired(
        trigger_id=trigger_id,
        firing_key=firing_key,
        factory=kind,
        instance=str(ULID()),
        input_sha256=canonical.hash,
        resolved_input=canonical.builtins if stub is None else UNSET,
        input_blob=UNSET if stub is None else stub,
    )
    return ProducerStart(fired=fired, input=_decoded_copy(canonical, given), parent=parent)


def _canonical_input(given: object) -> SafeCanonical:
    if given is None:
        return _CANONICAL_NONE
    check_input(given)
    canonical = try_canonical(given)
    if not canonical.ok:
        raise InputTypeError(
            f"producer input has no canonical form: {canonical.reason} at {canonical.at_path}"
        )
    return canonical


def _decoded_copy(canonical: SafeCanonical, given: object) -> object:
    if isinstance(given, Struct):
        return msgspec.json.decode(canonical.raw_bytes, type=type(given))
    return msgspec.json.decode(canonical.raw_bytes)
