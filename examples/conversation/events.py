# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The events of a conversation, and the View of its Turns that engine and instruments read."""

from __future__ import annotations

from msgspec import Struct

from substrate import kind_buffer


class Turn(Struct, frozen=True):
    speaker: int
    text: str
    round: int


class Converged(Struct, frozen=True):
    by: int


TRANSCRIPT = kind_buffer(Turn)
