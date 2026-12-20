# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Reads the arguments a model gives a tool: whole numbers, yes or no, paths and required values."""

from __future__ import annotations

from pathlib import Path
from typing import SupportsInt

from msgspec import UNSET, UnsetType


def positive_integer(value: str | SupportsInt | None, name: str, default: int) -> int:
    if value is None:
        return default
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValueError(
            f"{name} must be a whole number >= 1 (got {value!r}); omit it for {default}"
        ) from None
    if number < 1:
        raise ValueError(f"{name} must be >= 1 (got {number}); omit it for {default}")
    return number


def as_boolean(value: object) -> bool:
    if isinstance(value, str):
        return value.strip().lower() not in ("", "false", "0", "no", "off")
    return bool(value)


def resolve_path(root: Path, path: object) -> Path:
    return root / Path(str(path))


def require_argument[T](value: T | UnsetType, key: str, tool_name: str) -> T:
    if value is UNSET:
        raise ValueError(f"{tool_name}: missing required argument {key!r}")
    return value
