# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Topology that runs the writing of code inside a Producer and lets the artifact out."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path

from jinja2 import Environment
from msgspec import Struct

from substrate import Export, Initial, Topology, topology_producer
from substrate.models.model_call import Responder

from .writing import ArtifactReady, CheckedWriting


class OuterArtifact(Struct, frozen=True):
    declarations: int


class ProducerName(StrEnum):
    CHECKED_WRITING = "checked-writing"


class CodeSynthesis(Topology):
    def __init__(
        self,
        task: str,
        *,
        writer: Responder,
        prompts: Environment,
        inner_record: Path,
        deterministic: bool = False,
    ) -> None:
        artifact = Export(
            ArtifactReady,
            OuterArtifact,
            lambda ready: OuterArtifact(declarations=ready.declarations),
        )
        writing = topology_producer(
            CheckedWriting(task, writer=writer, prompts=prompts, deterministic=deterministic),
            (artifact,),
            record_root=inner_record.with_name,
            name=ProducerName.CHECKED_WRITING,
            deterministic=deterministic,
        )
        super().__init__(producers=(writing,), initial=(Initial(writing, inner_record.name),))
