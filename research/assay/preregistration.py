# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks a pre-registration file's fields and refuses a run whose arms differ from it."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from research.assay.suite import Arm

REQUIRED_COMPARATOR_FIELDS = ("source", "split", "model", "resolve_rate")

ARM_PARAM_KEYS = ("models", "n", "max_rounds")


class PreregistrationViolation(ValueError):
    def __init__(self, path: Path | str, reason: str, detail: str) -> None:
        super().__init__(f"pre-registration {path}: {reason} — {detail}")
        self.path = str(path)
        self.reason = reason
        self.detail = detail


@dataclass(frozen=True)
class Preregistration:
    path: str
    arms_hash: str
    comparator: dict[str, Any]
    raw: dict[str, Any]
    graded_rate_floor: float = 1.0


def _canonical_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True).encode()


def fingerprint(obj: Any) -> str:
    return hashlib.sha256(_canonical_bytes(obj)).hexdigest()[:12]


def arms_fingerprint(
    arms: Iterable[Arm],
    *,
    params_by_arm: Mapping[str, Mapping[str, Any]] | None = None,
) -> str:
    params_by_arm = params_by_arm or {}

    arm_names = {a.name for a in arms}
    stale = sorted(set(params_by_arm) - arm_names)
    if stale:
        raise ValueError(
            f"params_by_arm has keys with no matching arm: {stale}. Built arms: "
            f"{sorted(arm_names)!r}. This is almost always a rename mistake — every "
            "params_by_arm key must be the name of an arm being built."
        )

    def _row(a: Arm) -> dict[str, Any]:
        row: dict[str, Any] = {"name": a.name, "role": a.role}
        arm_params = params_by_arm.get(a.name, {})
        for key in ARM_PARAM_KEYS:
            if key in arm_params:
                val = arm_params[key]
                row[key] = sorted(val) if isinstance(val, list) else val
        return row

    payload = sorted([_row(a) for a in arms], key=lambda d: d["name"])
    return fingerprint(payload)


def load_preregistration(path: Path | str) -> Preregistration:
    p = Path(path)
    if not p.exists():
        raise PreregistrationViolation(
            p,
            "missing_file",
            f"expected a committed pre-reg at {p}; see docs/benchmarking/benchmarking-preregistration-template.md",
        )
    try:
        raw = json.loads(p.read_text())
    except json.JSONDecodeError as e:
        raise PreregistrationViolation(p, "not_json", str(e)) from e
    if not isinstance(raw, dict):
        raise PreregistrationViolation(
            p, "not_json", f"expected a JSON object at the top level, got {type(raw).__name__}"
        )
    arms_hash = raw.get("arms_hash")
    if not isinstance(arms_hash, str) or not arms_hash:
        raise PreregistrationViolation(
            p, "arms_mismatch", "arms_hash field is missing or not a non-empty string"
        )
    comparator = raw.get("comparator")
    if not isinstance(comparator, dict):
        raise PreregistrationViolation(
            p,
            "missing_comparator",
            "comparator: {source, split, model, resolve_rate} is required — a confirmatory number "
            "without a public anchor is unreadable (Kapoor & Narayanan 2024)",
        )
    missing = [f for f in REQUIRED_COMPARATOR_FIELDS if f not in comparator]
    if missing:
        raise PreregistrationViolation(
            p,
            "malformed_comparator",
            f"missing fields {missing}; need {list(REQUIRED_COMPARATOR_FIELDS)}",
        )
    rr = comparator.get("resolve_rate")
    if not isinstance(rr, int | float) or not (0.0 <= float(rr) <= 1.0):
        raise PreregistrationViolation(
            p, "malformed_comparator", f"resolve_rate must be a number in [0, 1]; got {rr!r}"
        )
    floor_raw = raw.get("graded_rate_floor", 1.0)
    if not isinstance(floor_raw, int | float) or not (0.0 <= float(floor_raw) <= 1.0):
        raise PreregistrationViolation(
            p,
            "malformed_graded_rate_floor",
            f"graded_rate_floor must be a number in [0, 1]; got {floor_raw!r}",
        )
    return Preregistration(
        path=str(p),
        arms_hash=arms_hash,
        comparator=comparator,
        raw=raw,
        graded_rate_floor=float(floor_raw),
    )


def check_arms_match(
    pre: Preregistration,
    arms: Sequence[Arm],
    *,
    params_by_arm: Mapping[str, Mapping[str, Any]] | None = None,
) -> None:
    observed = arms_fingerprint(arms, params_by_arm=params_by_arm)
    if observed != pre.arms_hash:
        raise PreregistrationViolation(
            pre.path,
            "arms_mismatch",
            f"observed arms_hash={observed} (arms={sorted(a.name for a in arms)!r}) "
            f"does not match pre-reg arms_hash={pre.arms_hash}; either the arms drifted or the "
            "pre-reg names a different matrix — either way, this is not a confirmatory run",
        )


def guard(
    preg_path: Path | str,
    arms: Sequence[Arm],
    *,
    params_by_arm: Mapping[str, Mapping[str, Any]] | None = None,
) -> Preregistration:
    pre = load_preregistration(preg_path)
    check_arms_match(pre, arms, params_by_arm=params_by_arm)
    return pre


__all__ = [
    "ARM_PARAM_KEYS",
    "PreregistrationViolation",
    "Preregistration",
    "REQUIRED_COMPARATOR_FIELDS",
    "arms_fingerprint",
    "check_arms_match",
    "fingerprint",
    "guard",
    "load_preregistration",
]
