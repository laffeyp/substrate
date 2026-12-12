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


def _resolved_input_fields(record: RecordWriter, resolved: Any) -> dict[str, Any]:
    """The TriggerFired input field(s): per D-5, EXACTLY ONE of `resolved_input`
    (inline, ≤ threshold) or `input_blob` (the BlobRef when oversized) is present; the
    hash is always recorded separately in input_sha256. None → an inline resolved_input
    of None. Raises (caught by the caller as InputBuildFailed) if non-canonical.

    The blob field is `input_blob` (carrying the BlobRef), NOT `$blob`: the locked v0.1
    schema named it `$blob`, but that produced the footgun `{"$blob": {"$blob": ...}}`
    (field key and BlobRef key collide). Renamed under P-TRIGGERFIRED-INPUT-BLOB
    (Architect-directed, carried ahead). The emission-payload blob case keeps the bare
    BlobRef shape — there the payload genuinely IS a BlobRef, so no collision."""
    if resolved is None:
        return {"resolved_input": None}
    safe_canonical = try_canonical(resolved)
    if not safe_canonical.ok:
        raise ValueError(
            f"resolved input not canonical: {safe_canonical.reason} at {safe_canonical.at_path}"
        )
    if safe_canonical.nbytes <= BLOB_THRESHOLD_BYTES:
        return {"resolved_input": safe_canonical.builtins}
    blob_reference = record.put_blob(safe_canonical.raw_bytes)
    return {"input_blob": {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}}
