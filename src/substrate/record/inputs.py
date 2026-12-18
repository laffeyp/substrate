# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks the types of a Producer's input and names the path of the first one refused."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from msgspec import Struct

from ..event import BlobRef
from ..exceptions import InputTypeError


def check_input(obj: Any, path: str = "$") -> None:
    if obj is None or isinstance(obj, (str, bool, int, float, BlobRef)):
        return
    if isinstance(obj, Struct):
        if not getattr(type(obj), "__struct_config__").frozen:
            raise InputTypeError(f"non-frozen Struct {type(obj).__name__} at {path} (§8.3)")
        return
    if isinstance(obj, (list, tuple)):
        for i, item in enumerate(obj):
            check_input(item, f"{path}[{i}]")
        return
    if isinstance(obj, (set, frozenset)):
        for item in obj:
            check_input(item, f"{path}{{}}")
        return
    if isinstance(obj, Mapping):
        for key, value in obj.items():
            if not isinstance(key, str):
                raise InputTypeError(f"non-str mapping key {key!r} at {path} (§8.3)")
            check_input(value, f"{path}.{key}")
        return
    if isinstance(obj, (bytes, bytearray)):
        raise InputTypeError(
            f"raw bytes at {path}: use a content-hash BlobRef or a fixed-size hex field (§4.2/§8.3)"
        )
    raise InputTypeError(
        f"value of type {type(obj).__name__} at {path} is not an accepted Producer input (§8.3); "
        "put execution resources in topology config"
    )
