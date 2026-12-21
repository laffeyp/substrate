# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The errors of the SWE-bench run: failures with a report's reason, and what is refused."""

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


class FirewallViolationError(ValueError):
    def __init__(self, instance_id: str, reason: str) -> None:
        super().__init__(f"instance {instance_id} fails the firewall: {reason}")
        self.instance_id = instance_id
        self.reason = reason


__all__ = [
    "ContainerCrashedError",
    "DockerDaemonError",
    "FirewallViolationError",
    "GitOperationFailedError",
    "HarnessError",
    "HarnessTimeoutError",
    "RefusedEditError",
    "SwebenchRunnerError",
]
