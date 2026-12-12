# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
import os as _os
from pathlib import Path as _Path


def substrate_home() -> _Path:
    """The root of substrate's per-user state tree.

    Returns ``Path(os.environ["SUBSTRATE_HOME"])`` when set, else ``Path.home() / ".substrate"``.
    """
    raw = _os.environ.get("SUBSTRATE_HOME")
    if raw:
        return _Path(raw)
    return _Path.home() / ".substrate"
