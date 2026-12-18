# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Producer-input resolution: a resolved input becomes its recorded fields, hash and copy."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

import msgspec
from msgspec import UNSET, Struct, UnsetType

from ..encoding import SafeCanonical, content_hash, try_canonical
from ..exceptions import InputTypeError
from ..record.inputs import check_input
from .payload_resolution import BLOB_THRESHOLD_BYTES

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter


@dataclass(frozen=True)
class ProducerInput:
    resolved_input: Any | UnsetType
    input_blob: Any | UnsetType
    sha256: str
    copy: object

    def __iter__(self) -> Iterator[Any]:
        if self.input_blob is UNSET:
            yield {"resolved_input": self.resolved_input}
        else:
            yield {"input_blob": self.input_blob}
        yield self.sha256
        yield self.copy


def producer_input(record: RecordWriter, resolved: object) -> ProducerInput:
    if resolved is None:
        return ProducerInput(
            resolved_input=None, input_blob=UNSET, sha256=content_hash(None), copy=None
        )
    check_input(resolved)
    canonical = try_canonical(resolved)
    if not canonical.ok:
        raise InputTypeError(
            f"producer input has no canonical form: {canonical.reason} at {canonical.at_path}"
        )
    resolved_input: Any | UnsetType = UNSET
    input_blob: Any | UnsetType = UNSET
    if canonical.nbytes <= BLOB_THRESHOLD_BYTES:
        resolved_input = canonical.builtins
    else:
        blob_reference = record.put_blob(canonical.raw_bytes)
        input_blob = {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}
    return ProducerInput(
        resolved_input=resolved_input,
        input_blob=input_blob,
        sha256=canonical.hash,
        copy=_decode_copy(canonical, resolved),
    )


def _decode_copy(canonical: SafeCanonical, resolved: object) -> object:
    if isinstance(resolved, Struct):
        return msgspec.json.decode(canonical.raw_bytes, type=type(resolved))
    return msgspec.json.decode(canonical.raw_bytes)
