# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The best-of-N example: several drafts of one answer, each verified, until one passes."""

from .verification import read_verdict, verify_by_check, verify_by_model

__all__ = ["read_verdict", "verify_by_check", "verify_by_model"]
