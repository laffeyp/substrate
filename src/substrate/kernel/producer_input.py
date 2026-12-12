# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Producer-input resolution: a resolved input becomes its recorded fields, hash and copy."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import msgspec
from msgspec import Struct

from .constants import BLOB_THRESHOLD_BYTES
from .encoding import content_hash, try_canonical
from .errors import InputTypeError
from .log.inputs import check_input

if TYPE_CHECKING:
    from .log.record_writer import RecordWriter


def producer_input(record: RecordWriter, resolved: Any) -> tuple[dict[str, Any], str, Any]:
    """The recorded input fields, `input_sha256` and the Producer's input, from one byte string
    (K267). The input's canonical bytes are built once: recorded (inline or as a blob), hashed,
    and decoded into a fresh value for the Producer. The Producer runs with exactly what the
    record holds, as its own copy: a change it makes reaches no View, no staged event and no
    other Producer (F-PROD-3 as amended 2026-10-09, isolation by copy). A value with no
    canonical form raises InputTypeError, recorded by the caller as InputBuildFailed.

    A frozen Struct input decodes back into its own type; any other input arrives as the
    record's JSON shape (dicts, lists, scalars)."""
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
