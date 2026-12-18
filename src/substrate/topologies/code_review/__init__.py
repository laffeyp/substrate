# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The code review topology, its reviewer roles and its CI configuration."""

from .ci_configuration import RECORD
from .topology import DEFAULT_ROLES, code_review_topology

__all__ = ["DEFAULT_ROLES", "RECORD", "code_review_topology"]
