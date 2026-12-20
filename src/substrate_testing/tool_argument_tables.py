# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Reads pinned tool-argument tables from JSON files into rows for parametrized tests."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable
from functools import cache
from pathlib import Path
from typing import Any


@cache
def _table(folder: Path, name: str) -> dict[str, Any]:
    table: dict[str, Any] = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
    return table


def pair(value: Iterable[object] | None) -> tuple[object, ...] | None:
    return None if value is None else tuple(value)


def table_rows(
    folder: Path, name: str, key: str, **convert: Callable[[Any], Any]
) -> list[tuple[Any, ...]]:
    return [
        tuple(convert[field](value) if field in convert else value for field, value in case.items())
        for case in _table(folder, name)[key]
    ]
