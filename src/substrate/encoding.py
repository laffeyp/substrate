# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Canonical encoding: the one byte form of a value, which every content hash is taken over."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

import msgspec
import rfc8785

from .exceptions import NonCanonicalValueError

JSON_SAFE_INT_MAX = 2**53 - 1
JSON_SAFE_INT_MIN = -(2**53 - 1)

type CanonicalValue = (
    None
    | bool
    | int
    | float
    | str
    | list[CanonicalValue]
    | tuple[CanonicalValue, ...]
    | dict[str, CanonicalValue]
)


class EncodingFailure(StrEnum):
    NOT_ENCODABLE = "unknown_kind"
    NOT_CANONICAL = "non_canonical_value"


def _check_text(text: str, path: str) -> None:
    try:
        text.encode()
    except UnicodeEncodeError as error:
        raise NonCanonicalValueError("text that is not valid Unicode", path) from error


def _check(node: object, path: str = "$") -> None:
    if node is None or isinstance(node, bool):
        return
    if isinstance(node, int):
        if not (JSON_SAFE_INT_MIN <= node <= JSON_SAFE_INT_MAX):
            raise NonCanonicalValueError(
                f"int {node} outside JCS-safe range "
                f"[-(2^53-1), 2^53-1]; declare it as a string field",
                path,
            )
        return
    if isinstance(node, float):
        if node != node or node in (float("inf"), float("-inf")):
            raise NonCanonicalValueError("non-finite float (JCS has no NaN/Inf form)", path)
        return
    if isinstance(node, str):
        _check_text(node, path)
        return
    if isinstance(node, (list, tuple)):
        for i, item in enumerate(node):
            _check(item, f"{path}[{i}]")
        return
    if isinstance(node, dict):
        for key, value in node.items():
            if not isinstance(key, str):
                raise NonCanonicalValueError(f"non-str dict key {key!r}", path)
            _check_text(key, path)
            _check(value, f"{path}.{key}")
        return
    raise NonCanonicalValueError(f"type {type(node).__name__} is not in the JCS whitelist", path)


def to_canonical_builtins(obj: object) -> CanonicalValue:
    builtins: CanonicalValue = msgspec.to_builtins(obj)
    _check(builtins)
    return builtins


def canonical_bytes(obj: object) -> bytes:
    return rfc8785.dumps(to_canonical_builtins(obj))


def sha256_hex(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def content_hash(obj: object) -> str:
    return sha256_hex(canonical_bytes(obj))


@dataclass(frozen=True)
class SafeCanonical:
    ok: bool
    builtins: Any = None
    raw_bytes: bytes = b""
    hash: str = ""
    nbytes: int = 0
    reason: EncodingFailure | None = None
    at_path: str | None = None
    raw: Any = None


def safe_raw(obj: object) -> CanonicalValue:
    try:
        builtins = msgspec.to_builtins(obj)
    except Exception:  # noqa: BLE001 — diagnostic rendering of an arbitrary value must never raise
        return repr(obj)
    return _stringify_non_canonical(builtins)


def _escape_surrogates(text: str) -> str:
    return text.encode(errors="backslashreplace").decode()


def _stringify_non_canonical(node: object) -> CanonicalValue:
    if node is None or isinstance(node, bool):
        return node
    if isinstance(node, str):
        return _escape_surrogates(node)
    if isinstance(node, int):
        if JSON_SAFE_INT_MIN <= node <= JSON_SAFE_INT_MAX:
            return node
        return repr(node)
    if isinstance(node, float):
        if node != node or node in (float("inf"), float("-inf")):
            return repr(node)
        return node
    if isinstance(node, (list, tuple)):
        return [_stringify_non_canonical(item) for item in node]
    if isinstance(node, dict):
        return {
            _escape_surrogates(key if isinstance(key, str) else repr(key)): (
                _stringify_non_canonical(value)
            )
            for key, value in node.items()
        }
    return repr(node)


def try_canonical(obj: object) -> SafeCanonical:
    try:
        builtins = msgspec.to_builtins(obj)
    except Exception as exc:  # noqa: BLE001 — the writer's ingestion boundary: any value, never a crash
        return SafeCanonical(ok=False, reason=EncodingFailure.NOT_ENCODABLE, raw=repr(exc))
    try:
        _check(builtins)
    except NonCanonicalValueError as exc:
        return SafeCanonical(
            ok=False,
            reason=EncodingFailure.NOT_CANONICAL,
            at_path=exc.at_path,
            raw=_stringify_non_canonical(builtins),
        )
    try:
        raw_bytes = rfc8785.dumps(builtins)
    except (
        rfc8785.CanonicalizationError
    ):  # pragma: no cover - the whitelist guarantees encodability
        return SafeCanonical(
            ok=False,
            reason=EncodingFailure.NOT_CANONICAL,
            raw=_stringify_non_canonical(builtins),
        )
    return SafeCanonical(
        ok=True,
        builtins=builtins,
        raw_bytes=raw_bytes,
        hash=sha256_hex(raw_bytes),
        nbytes=len(raw_bytes),
    )
