# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The code synthesis example: code is checked while it is written, in a run of its own."""

from .topology import CodeSynthesis, OuterArtifact
from .writing import (
    ArtifactReady,
    CheckedWriting,
    CodeChunk,
    Declaration,
    DeclarationChecked,
    given_writing,
    model_writing,
)

__all__ = [
    "ArtifactReady",
    "CheckedWriting",
    "CodeChunk",
    "CodeSynthesis",
    "Declaration",
    "DeclarationChecked",
    "OuterArtifact",
    "given_writing",
    "model_writing",
]
