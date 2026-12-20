# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Helpers that more than one area of the library calls."""

from __future__ import annotations

import os
import re
from pathlib import Path


def describe_error(exc: BaseException, *, _depth: int = 0) -> str:
    text = str(exc)
    head = f"{type(exc).__name__}: {text}" if text else type(exc).__name__
    cause = exc.__cause__
    if cause is not None and _depth < 2:
        return f"{head}; caused by {describe_error(cause, _depth=_depth + 1)}"
    return head


def kebab(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower().replace("_", "-")


def substrate_home() -> Path:
    configured = os.environ.get("SUBSTRATE_HOME")
    return Path(configured) if configured else Path.home() / ".substrate"
