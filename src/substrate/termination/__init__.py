# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The TerminationPolicy part: the policy and the standard recipes built on it."""

from .policy import Decision, TermContext, TerminationPolicy, quiescence
from .recipes import (
    all_completed,
    all_of,
    any_of,
    cancel_all_others,
    finalise_on,
    pause_await_input,
    threshold_count,
)

__all__ = [
    "Decision",
    "TermContext",
    "TerminationPolicy",
    "quiescence",
    "all_completed",
    "all_of",
    "any_of",
    "cancel_all_others",
    "finalise_on",
    "pause_await_input",
    "threshold_count",
]
