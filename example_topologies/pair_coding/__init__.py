# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Pair coding: a driver writes a program in parts, and a navigator comments on each."""

from .topology import BoundaryKind, ChunkBoundary, CodeChunk, PairCoding, Suggestion

__all__ = ["BoundaryKind", "ChunkBoundary", "CodeChunk", "PairCoding", "Suggestion"]
