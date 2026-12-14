# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Producer-input resolution: a resolved input becomes its recorded fields, hash and copy."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import msgspec
from msgspec import Struct

from .._support.limits import BLOB_THRESHOLD_BYTES
from .._support.encoding import content_hash, try_canonical
from .._support.errors import InputTypeError
from ..record.inputs import check_input

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter


def producer_input(record: RecordWriter, resolved: Any) -> tuple[dict[str, Any], str, Any]:
    if resolved is None:
        return {"resolved_input": None}, content_hash(None), None
    check_input(resolved)
    safe_canonical = try_canonical(resolved)
    if not safe_canonical.ok:
        raise InputTypeError(
            f"producer input has no canonical form: {safe_canonical.reason} at "
            f"{safe_canonical.at_path}"
        )
    if safe_canonical.nbytes <= BLOB_THRESHOLD_BYTES:
        fields: dict[str, Any] = {"resolved_input": safe_canonical.builtins}
    else:
        blob_reference = record.put_blob(safe_canonical.raw_bytes)
        fields = {"input_blob": {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}}
    if isinstance(resolved, Struct):
        copy = msgspec.json.decode(safe_canonical.raw_bytes, type=type(resolved))
    else:
        copy = msgspec.json.decode(safe_canonical.raw_bytes)
    return fields, safe_canonical.hash, copy
