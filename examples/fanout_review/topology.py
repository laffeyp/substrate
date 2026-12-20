# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Topology that records the changes under review and has the code review judge them."""

from __future__ import annotations

from collections.abc import Mapping

from msgspec import Struct

from substrate import Initial, Topology, input_producer
from substrate.models.model_call import Responder
from substrate.topologies.code_review import code_review_topology


class ReviewSubject(Struct, frozen=True):
    ref: str
    content: str


SUBJECT = input_producer(ReviewSubject)


class FanoutReview(Topology):
    def __init__(
        self,
        subject: ReviewSubject,
        *,
        reviewers: Mapping[str, Responder],
        judge: Responder,
        quorum: int = 3,
        deterministic: bool = False,
    ) -> None:
        panel = code_review_topology(
            subject.content,
            responders=reviewers,
            judge=judge,
            roles=tuple(reviewers),
            quorum=min(quorum, len(reviewers)),
            deterministic=deterministic,
        )
        super().__init__(
            producers=(SUBJECT,),
            includes=(panel,),
            initial=(Initial(SUBJECT, subject), *panel.initial),
            termination=panel.termination,
        )
