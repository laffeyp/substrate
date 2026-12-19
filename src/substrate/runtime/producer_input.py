# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Producer-input resolution: a resolved input becomes its recorded fields, hash and copy."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

import msgspec
from msgspec import UNSET, Struct, UnsetType

from ..encoding import SafeCanonical, content_hash, try_canonical
from ..exceptions import InputTypeError
from ..record.inputs import check_input

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter


@dataclass(frozen=True)
class ProducerInput:
    resolved_input: Any | UnsetType
    input_blob: Any | UnsetType
    sha256: str
    copy: object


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
    stub = record.offload(canonical)
    return ProducerInput(
        resolved_input=canonical.builtins if stub is None else UNSET,
        input_blob=UNSET if stub is None else stub,
        sha256=canonical.hash,
        copy=_decode_copy(canonical, resolved),
    )


def _decode_copy(canonical: SafeCanonical, resolved: object) -> object:
    if isinstance(resolved, Struct):
        return msgspec.json.decode(canonical.raw_bytes, type=type(resolved))
    return msgspec.json.decode(canonical.raw_bytes)
