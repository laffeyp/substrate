# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Topology that runs the writing of code inside a Producer and lets the artifact out."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path

from msgspec import Struct

from substrate import Export, Initial, Producer, Topology, topology_producer
from substrate_language_models.model_call import ModelUsage

from .writing import ArtifactReady, CheckedWriting, CodeChunk


class OuterArtifact(Struct, frozen=True):
    declarations: int


class ProducerName(StrEnum):
    CHECKED_WRITING = "checked-writing"


class CodeSynthesis(Topology):
    def __init__(
        self,
        writing: Producer[None, CodeChunk | ModelUsage],
        *,
        inner_record: Path,
    ) -> None:
        artifact = Export(
            ArtifactReady,
            OuterArtifact,
            lambda ready: OuterArtifact(declarations=ready.declarations),
        )
        checked = topology_producer(
            CheckedWriting(writing),
            (artifact,),
            record_root=inner_record.with_name,
            name=ProducerName.CHECKED_WRITING,
            deterministic=writing.deterministic,
        )
        super().__init__(producers=(checked,), initial=(Initial(checked, inner_record.name),))
