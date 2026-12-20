# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The error a cancelled tool raises; its name without `Error` is a deprecated alias."""


class ToolCancelledError(Exception):
    pass


ToolCancelled = ToolCancelledError
