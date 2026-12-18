# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The error the command-line adapter raises when a harness stream reports a failure."""

from __future__ import annotations


class HarnessStreamError(RuntimeError):
    pass
