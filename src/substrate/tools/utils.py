# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Reads the arguments a model gives a tool: whole numbers, yes or no, paths and required values."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from msgspec import UNSET


def positive_integer(value: Any, name: str, default: int) -> int:
    if value is None:
        return default
    try:
        n = int(value)
    except (TypeError, ValueError):
        raise ValueError(
            f"{name} must be a whole number >= 1 (got {value!r}); omit it for {default}"
        ) from None
    if n < 1:
        raise ValueError(f"{name} must be >= 1 (got {n}); omit it for {default}")
    return n


def as_boolean(v: Any) -> bool:
    if isinstance(v, str):
        return v.strip().lower() not in ("", "false", "0", "no", "off")
    return bool(v)


def resolve_path(root: Path, p: Any) -> Path:
    return root / Path(str(p))


def require_argument(value: Any, key: str, tool_name: str) -> Any:
    if value is UNSET:
        raise ValueError(f"{tool_name}: missing required argument {key!r}")
    return value
