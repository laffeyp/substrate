# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Moves PYTHONHOME aside for child processes and restores it for the app's own interpreter."""

from __future__ import annotations

import os
from collections.abc import Mapping

OWN_PYTHONHOME = "SUBSTRATE_PYTHONHOME"


def release_python_home() -> None:
    home = os.environ.pop("PYTHONHOME", None)
    if home is not None:
        os.environ[OWN_PYTHONHOME] = home


def own_interpreter_env(env: Mapping[str, str] | None = None) -> dict[str, str]:
    out = dict(os.environ if env is None else env)
    home = out.get(OWN_PYTHONHOME)
    if home and "PYTHONHOME" not in out:
        out["PYTHONHOME"] = home
    return out


__all__ = ["OWN_PYTHONHOME", "own_interpreter_env", "release_python_home"]
