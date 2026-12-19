# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `producer/producer.py`, deprecated and kept for the modules that import it."""

from collections.abc import Callable
from typing import Any

from .producer import Body, Producer, ProducerKind

ProducerFactory = Callable[[], Body[Any, Any]]

__all__ = ["Body", "Producer", "ProducerFactory", "ProducerKind"]
