# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The error of `append_at_rest`, deprecated with it."""

from __future__ import annotations

from ..exceptions import SubstrateError


class RecordNotAtRestError(SubstrateError, RuntimeError):
    pass
