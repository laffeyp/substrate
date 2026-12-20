# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The fan-out review example: a repository's changes, read by one reviewer for each role."""

from .topology import FanoutReview, ReviewSubject

__all__ = ["FanoutReview", "ReviewSubject"]
