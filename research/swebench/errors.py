# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Exception types for Docker, git and harness failures, each with the reason a report gives."""

from __future__ import annotations

from substrate_assays.assay_format import (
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


class ContainerCrashedError(SwebenchRunnerError):
    reason = REASON_CONTAINER_CRASHED


class GitOperationFailedError(SwebenchRunnerError):
    reason = REASON_GIT_ERROR


class HarnessTimeoutError(SwebenchRunnerError):
    reason = REASON_TIMED_OUT


class HarnessError(SwebenchRunnerError):
    reason = REASON_HARNESS_ERROR


class RefusedEditError(Exception):
    pass


__all__ = [
    "ContainerCrashedError",
    "DockerDaemonError",
    "GitOperationFailedError",
    "HarnessError",
    "HarnessTimeoutError",
    "RefusedEditError",
    "SwebenchRunnerError",
]
