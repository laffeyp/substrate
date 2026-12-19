# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `trigger/trigger.py`, deprecated and kept for the modules that import it."""

from .trigger import (
    Cooldown,
    FiringPolicy,
    Logical,
    Once,
    PerEvent,
    PerKey,
    Trigger,
    TriggerId,
    WallClock,
    WhileTrue,
)

__all__ = [
    "Cooldown",
    "FiringPolicy",
    "Logical",
    "Once",
    "PerEvent",
    "PerKey",
    "Trigger",
    "TriggerId",
    "WallClock",
    "WhileTrue",
]
