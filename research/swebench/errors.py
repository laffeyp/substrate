# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Typed exception hierarchy for the SWE-bench runner (F4, holistic review 2026-08-10).

Substrate ships its own exception hierarchy at `src/substrate/errors.py` for record + runtime
errors (`SubstrateError`, `BusLockedError`, `ProducerNotFound`, etc.); SWE-bench needs a
separate set for the boundary between the assay and the outside world (Docker, git, the
official harness). String-matching `repr(exc)` for `"docker"` / `"container"` / `"git"` is the
exact drift pattern Substrate's own typed hierarchy exists to eliminate.

Every exception here IS-A `SwebenchRunnerError`, itself a `RuntimeError` so an existing
broad handler keeps working. New code catches by type. `reason` is the shared closed-set
string from `_HARNESS_REASONS` at `assay/swebench.py`, so the runner's typed row and the
oracle's `Verdict.NO_VERDICT` reason field carry the SAME wire form — one lexicon across the
whole boundary (H-3 ratified 2026-08-10)."""

from __future__ import annotations

from substrate.evaluation.assay_format import (
    REASON_CONTAINER_CRASHED,
    REASON_DOCKER_ERROR,
    REASON_GIT_ERROR,
    REASON_HARNESS_ERROR,
    REASON_TIMED_OUT,
)


class SwebenchRunnerError(RuntimeError):
    reason: str = ""

    def __init__(self, detail: str = "") -> None:
        super().__init__(detail)
        self.detail = detail


class DockerDaemonError(SwebenchRunnerError):
    reason = REASON_DOCKER_ERROR


class ContainerCrashed(SwebenchRunnerError):
    reason = REASON_CONTAINER_CRASHED


class GitOperationFailed(SwebenchRunnerError):
    reason = REASON_GIT_ERROR


class HarnessTimeout(SwebenchRunnerError):
    reason = REASON_TIMED_OUT


class HarnessError(SwebenchRunnerError):
    reason = REASON_HARNESS_ERROR


__all__ = [
    "ContainerCrashed",
    "DockerDaemonError",
    "GitOperationFailed",
    "HarnessError",
    "HarnessTimeout",
    "SwebenchRunnerError",
]
