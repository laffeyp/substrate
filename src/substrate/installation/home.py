# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Finds the directory substrate keeps its state in: `$SUBSTRATE_HOME`, else `~/.substrate`."""

import os as _os
from pathlib import Path as _Path


def substrate_home() -> _Path:
    raw = _os.environ.get("SUBSTRATE_HOME")
    if raw:
        return _Path(raw)
    return _Path.home() / ".substrate"
