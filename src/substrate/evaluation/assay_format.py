# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines the assays' verdicts and failure reasons, and reads and writes their result files."""

from __future__ import annotations

import enum
import hashlib
import json
from pathlib import Path
from typing import Any, TypedDict

CODING_ASSAY_KIND = "coding"
SWEBENCH_ASSAY_KIND = "swebench"


class CellSource(enum.StrEnum):
    RUN = "run"
    SALVAGE = "salvage"
    ERROR = "error"


class Verdict(enum.StrEnum):
    PASS = "pass"  # noqa: S105 — a verdict word, not a credential
    FAIL = "fail"
    NO_VERDICT = "no_verdict"


REASON_TIMED_OUT = "timed_out"
REASON_CONTAINER_CRASHED = "container_crashed"
REASON_DOCKER_ERROR = "docker_error"
REASON_HARNESS_ERROR = "harness_error"
REASON_GIT_ERROR = "git_error"
REASON_FIREWALL_VIOLATION = "firewall_violation"
REASON_RATE_LIMITED = "rate_limited"


def classify_reason_string(message: str) -> str:
    m = message.lower()
    if "docker" in m or "container" in m:
        return REASON_DOCKER_ERROR
    if "git" in m:
        return REASON_GIT_ERROR
    if "rate" in m and "limit" in m:
        return REASON_RATE_LIMITED
    if "timeout" in m or "timed out" in m:
        return REASON_TIMED_OUT
    return REASON_HARNESS_ERROR


def read_meta(cells_path: Path) -> dict[str, Any]:
    meta = cells_path.with_suffix(".meta.json")
    return json.loads(meta.read_text()) if meta.exists() else {}


def read_rows(cells_path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in cells_path.read_text().splitlines() if line.strip()]


REPORT_FILE_NAME = "report.json"


class ReportFile(TypedDict):
    meta: dict[str, Any]
    report: dict[str, Any]


def report_path(cells_path: Path) -> Path:
    if cells_path.stem == "cells":
        return cells_path.with_name(REPORT_FILE_NAME)
    return cells_path.with_suffix(".report.json")


def write_report(cells_path: Path, report: ReportFile) -> Path:
    path = report_path(cells_path)
    path.write_text(json.dumps(report, indent=2))
    return path


def read_report(cells_path: Path) -> ReportFile | None:
    path = report_path(cells_path)
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    return ReportFile(meta=data["meta"], report=data["report"])


def read_cases_sidecar(cells_path: Path) -> list[dict[str, Any]]:
    sidecar = cells_path.with_suffix(".cases.json")
    if not sidecar.exists():
        return []
    data = json.loads(sidecar.read_text())
    if not isinstance(data, list):
        raise ValueError(
            f"{sidecar} malformed: expected a JSON array of case descriptors, got {type(data).__name__}"
        )
    return data


def provenance_status(meta: dict[str, Any], rows: list[dict[str, Any]]) -> str:
    stored = meta.get("config_fp")
    cell_fps = {str(r.get("config_fp")) for r in rows if r.get("config_fp")}
    if not stored and not cell_fps:
        return "unverified"
    config = {k: v for k, v in meta.items() if k not in ("config_fp", "run_id", "_provenance")}
    recomputed = (
        hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()[:12]
        if config
        else None
    )
    if stored and recomputed is not None and stored != recomputed:
        return "tampered"
    if stored and cell_fps and cell_fps != {str(stored)}:
        return "tampered"
    if stored and recomputed == stored:
        return "verified"
    return "unverified"
