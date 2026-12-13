# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations

import json
from collections.abc import Callable
from functools import cache
from pathlib import Path
from typing import Any

TABLE_FOLDER = Path(__file__).resolve().parents[1] / "fixtures" / "tool_args"


@cache
def _table(name: str) -> dict[str, Any]:
    return json.loads((TABLE_FOLDER / f"{name}.json").read_text(encoding="utf-8"))


def pair(value: Any) -> tuple[Any, ...] | None:
    return None if value is None else tuple(value)


def table_rows(name: str, key: str, **convert: Callable[[Any], Any]) -> list[tuple[Any, ...]]:
    return [
        tuple(convert[field](value) if field in convert else value for field, value in case.items())
        for case in _table(name)[key]
    ]
