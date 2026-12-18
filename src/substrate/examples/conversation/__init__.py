# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Exports the turn-based conversation engine: its Topology, speakers, transcript and slots."""

from substrate.examples.conversation.engine import (
    CG_SLOT,
    REPAIR_SLOT,
    TRANSCRIPT,
    Turn,
    conversation_topology,
    instrument,
    speakers,
)

__all__ = [
    "CG_SLOT",
    "REPAIR_SLOT",
    "TRANSCRIPT",
    "Turn",
    "conversation_topology",
    "instrument",
    "speakers",
]
