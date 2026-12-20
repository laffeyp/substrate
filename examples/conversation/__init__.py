# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The turn-based conversation that four of the examples configure."""

from .events import Turn
from .topology import Conversation, Outcome, Speaker

__all__ = ["Conversation", "Outcome", "Speaker", "Turn"]
