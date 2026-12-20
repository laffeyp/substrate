# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The error a pre-registration is refused with, and the reasons it gives."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path


class ViolationReason(StrEnum):
    MISSING_FILE = "missing_file"
    NOT_JSON = "not_json"
    ARMS_MISMATCH = "arms_mismatch"
    MISSING_COMPARATOR = "missing_comparator"
    MALFORMED_COMPARATOR = "malformed_comparator"
    MALFORMED_GRADED_RATE_FLOOR = "malformed_graded_rate_floor"


class PreregistrationViolationError(ValueError):
    def __init__(self, path: Path | str, reason: ViolationReason, detail: str) -> None:
        super().__init__(f"pre-registration {path}: {reason} — {detail}")
        self.path = str(path)
        self.reason = reason
        self.detail = detail
