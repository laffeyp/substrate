# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `substrate_command_line.interpreter`."""

from substrate_command_line.interpreter import (
    OWN_PYTHONHOME,
    own_interpreter_env,
    release_python_home,
)

__all__ = ["OWN_PYTHONHOME", "own_interpreter_env", "release_python_home"]
