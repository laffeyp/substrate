# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""fanout_review — the code-review panel on a REAL git diff (application-parity W1.1).

The agent-CLI "fan out a review over the changed files" pattern is `code_review_topology`
already: N role reviewers in parallel, a quorum-gated judge, cancel-all-others. The only
missing piece was real input. `changed_files` gathers a repo's diff (read-only git); the
topology hands it to the existing panel AND emits it as a `ReviewSubject` event so the record
carries WHAT WAS REVIEWED, not just the verdict. One record-completeness kind,
locked in `process/signals/applications-vocabulary.md`; otherwise it reuses code_review's kinds.
"""

from __future__ import annotations

import subprocess
from collections.abc import AsyncIterator, Callable, Mapping
from pathlib import Path
from typing import Any

from msgspec import Struct

from ...agents.model_call import Responder
from ...kernel.topology import Initial, Topology
from ...kernel.producer import Producer
from ...agents.patterns.code_review import DEFAULT_ROLES, code_review_topology

_MAX_DIFF_CHARS = 24_000


class ReviewSubject(Struct, frozen=True):
    ref: str
    chars: int
    content: str


def _subject_factory(ref: str, code: str) -> Callable[[Any], AsyncIterator[ReviewSubject]]:
    async def subject(_inp: Any) -> AsyncIterator[ReviewSubject]:
        yield ReviewSubject(ref=ref, chars=len(code), content=code)

    return subject


def changed_files(repo: str | Path, ref: str = "HEAD~1") -> str:
    repo = Path(repo).expanduser()
    tracked = subprocess.run(
        ["git", "-C", str(repo), "diff", ref],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    others = subprocess.run(
        ["git", "-C", str(repo), "ls-files", "--others", "--exclude-standard"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    new_blocks = []
    for f in others:
        block = subprocess.run(
            ["git", "-C", str(repo), "diff", "--no-index", "--", "/dev/null", f],
            capture_output=True,
            text=True,
            check=False,
        ).stdout
        if block:
            new_blocks.append(block)
    out = "\n".join([tracked, *new_blocks]).strip()
    if not out:
        return f"(no changes between {ref} and the working tree in {repo}, and no new files)"
    if len(out) > _MAX_DIFF_CHARS:
        out = (
            out[:_MAX_DIFF_CHARS]
            + f"\n\n[diff truncated at {_MAX_DIFF_CHARS} chars — narrow the ref]"
        )
    return out


def fanout_review_topology(
    repo: str | Path,
    *,
    responders: Mapping[str, Responder],
    judge: Responder,
    ref: str = "HEAD~1",
    roles: tuple[str, ...] = DEFAULT_ROLES,
    quorum: int = 3,
    deterministic: bool = True,
    slow_roles: frozenset[str] = frozenset(),
    linger_seconds: float = 0.0,
) -> Topology:
    code = changed_files(repo, ref)
    effective_quorum = min(quorum, len(roles)) if roles else quorum
    inner = code_review_topology(
        code,
        responders=responders,
        judge=judge,
        roles=roles,
        quorum=effective_quorum,
        deterministic=deterministic,
        slow_roles=slow_roles,
        linger_seconds=linger_seconds,
    )
    subject: Producer[Any, Any] = Producer(
        _subject_factory(ref, code), (ReviewSubject,), deterministic=deterministic
    )
    panel = inner.as_fragment()
    return Topology(
        producers=(subject, *panel.producers),
        views=panel.views,
        triggers=panel.triggers,
        routes=panel.routes,
        initial=(Initial(subject, None), *inner.initial),
        termination=inner.termination,
    )
