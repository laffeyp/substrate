# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Producer part: the declaration, its body types, and the shapes the runtime drives."""

from .definition import (
    Body,
    ContextBody,
    EmbeddedShape,
    Producer,
    ProducerKind,
    ProducerShape,
)
from .exceptions import EmbeddedRunFailed, InnerRootRequired

__all__ = [
    "Producer",
    "Body",
    "ContextBody",
    "EmbeddedShape",
    "ProducerKind",
    "ProducerShape",
    "EmbeddedRunFailed",
    "InnerRootRequired",
]
