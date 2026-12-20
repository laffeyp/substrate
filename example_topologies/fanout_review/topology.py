# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Topology that records the changes under review and has the code review judge them."""

from __future__ import annotations

from collections.abc import Mapping

from msgspec import Struct

from substrate import Initial, Topology, input_producer
from substrate_language_models.model_call import Responder
from substrate.topologies.code_review import code_review_topology


class ReviewSubject(Struct, frozen=True):
    ref: str
    chars: int
    content: str

    @classmethod
    def of(cls, compared_with: str, content: str) -> ReviewSubject:
        return cls(ref=compared_with, chars=len(content), content=content)


SUBJECT = input_producer(ReviewSubject)


class FanoutReview(Topology):
    def __init__(
        self,
        subject: ReviewSubject,
        *,
        reviewers: Mapping[str, Responder],
        judge: Responder,
        roles: tuple[str, ...] | None = None,
        quorum: int = 3,
        slow_roles: frozenset[str] = frozenset(),
        linger_seconds: float = 0.0,
        deterministic: bool = False,
    ) -> None:
        reviewing = tuple(reviewers) if roles is None else roles
        panel = code_review_topology(
            subject.content,
            responders=reviewers,
            judge=judge,
            roles=reviewing,
            quorum=min(quorum, len(reviewing)),
            slow_roles=slow_roles,
            linger_seconds=linger_seconds,
            deterministic=deterministic,
        )
        super().__init__(
            producers=(SUBJECT,),
            includes=(panel,),
            initial=(Initial(SUBJECT, subject), *panel.initial),
            termination=panel.termination,
        )
