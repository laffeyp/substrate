# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks a pre-registration file's fields and refuses a run whose arms differ from it."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TypeGuard

from research.assay.exceptions import PreregistrationViolationError, ViolationReason
from research.assay.suite import Arm

REQUIRED_COMPARATOR_FIELDS = ("source", "split", "model", "resolve_rate")

ARM_PARAM_KEYS = ("models", "n", "max_rounds")

type ArmParameters = Mapping[str, Mapping[str, object]]


@dataclass(frozen=True)
class Preregistration:
    path: str
    arms_hash: str
    comparator: dict[str, Any]
    raw: dict[str, Any]
    graded_rate_floor: float = 1.0


def fingerprint(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()[:12]


def arms_fingerprint(arms: Iterable[Arm], *, params_by_arm: ArmParameters | None = None) -> str:
    built = sorted(arms, key=lambda arm: arm.name)
    parameters = params_by_arm or {}
    _refuse_parameters_of_no_arm(built, parameters)
    return fingerprint([_arm_row(arm, parameters.get(arm.name, {})) for arm in built])


def _refuse_parameters_of_no_arm(arms: Sequence[Arm], parameters: ArmParameters) -> None:
    names = {arm.name for arm in arms}
    stale = sorted(set(parameters) - names)
    if stale:
        raise ValueError(
            f"params_by_arm has keys with no matching arm: {stale}. Built arms: "
            f"{sorted(names)!r}. This is almost always a rename mistake — every "
            "params_by_arm key must be the name of an arm being built."
        )


def _arm_row(arm: Arm, parameters: Mapping[str, object]) -> dict[str, object]:
    row: dict[str, object] = {"name": arm.name, "role": arm.role}
    for key in ARM_PARAM_KEYS:
        if key in parameters:
            value = parameters[key]
            row[key] = sorted(value) if isinstance(value, list) else value
    return row


def load_preregistration(path: Path | str) -> Preregistration:
    place = Path(path)
    raw = _read_object(place)
    return Preregistration(
        path=str(place),
        arms_hash=_arms_hash(place, raw),
        comparator=_comparator(place, raw),
        raw=raw,
        graded_rate_floor=_graded_rate_floor(place, raw),
    )


def _read_object(place: Path) -> dict[str, Any]:
    if not place.exists():
        raise PreregistrationViolationError(
            place,
            ViolationReason.MISSING_FILE,
            f"expected a committed pre-reg at {place}; "
            "see docs/benchmarking/benchmarking-preregistration-template.md",
        )
    try:
        raw = json.loads(place.read_text())
    except json.JSONDecodeError as error:
        raise PreregistrationViolationError(place, ViolationReason.NOT_JSON, str(error)) from error
    if not isinstance(raw, dict):
        raise PreregistrationViolationError(
            place,
            ViolationReason.NOT_JSON,
            f"expected a JSON object at the top level, got {type(raw).__name__}",
        )
    return raw


def _arms_hash(place: Path, raw: Mapping[str, object]) -> str:
    arms_hash = raw.get("arms_hash")
    if not isinstance(arms_hash, str) or not arms_hash:
        raise PreregistrationViolationError(
            place,
            ViolationReason.ARMS_MISMATCH,
            "arms_hash field is missing or not a non-empty string",
        )
    return arms_hash


def _comparator(place: Path, raw: Mapping[str, object]) -> dict[str, Any]:
    comparator = raw.get("comparator")
    if not isinstance(comparator, dict):
        raise PreregistrationViolationError(
            place,
            ViolationReason.MISSING_COMPARATOR,
            "comparator: {source, split, model, resolve_rate} is required — a confirmatory number "
            "without a public anchor is unreadable (Kapoor & Narayanan 2024)",
        )
    missing = [field for field in REQUIRED_COMPARATOR_FIELDS if field not in comparator]
    if missing:
        raise PreregistrationViolationError(
            place,
            ViolationReason.MALFORMED_COMPARATOR,
            f"missing fields {missing}; need {list(REQUIRED_COMPARATOR_FIELDS)}",
        )
    rate = comparator["resolve_rate"]
    if not _is_rate(rate):
        raise PreregistrationViolationError(
            place,
            ViolationReason.MALFORMED_COMPARATOR,
            f"resolve_rate must be a number in [0, 1]; got {rate!r}",
        )
    return comparator


def _graded_rate_floor(place: Path, raw: Mapping[str, object]) -> float:
    floor = raw.get("graded_rate_floor", 1.0)
    if not _is_rate(floor):
        raise PreregistrationViolationError(
            place,
            ViolationReason.MALFORMED_GRADED_RATE_FLOOR,
            f"graded_rate_floor must be a number in [0, 1]; got {floor!r}",
        )
    return float(floor)


def _is_rate(value: object) -> TypeGuard[float]:
    return isinstance(value, int | float) and 0.0 <= value <= 1.0


def check_arms_match(
    pre: Preregistration, arms: Sequence[Arm], *, params_by_arm: ArmParameters | None = None
) -> None:
    observed = arms_fingerprint(arms, params_by_arm=params_by_arm)
    if observed != pre.arms_hash:
        raise PreregistrationViolationError(
            pre.path,
            ViolationReason.ARMS_MISMATCH,
            f"observed arms_hash={observed} (arms={sorted(arm.name for arm in arms)!r}) "
            f"does not match pre-reg arms_hash={pre.arms_hash}; either the arms drifted or the "
            "pre-reg names a different matrix — either way, this is not a confirmatory run",
        )


def guard(
    preg_path: Path | str, arms: Sequence[Arm], *, params_by_arm: ArmParameters | None = None
) -> Preregistration:
    pre = load_preregistration(preg_path)
    check_arms_match(pre, arms, params_by_arm=params_by_arm)
    return pre


__all__ = [
    "ARM_PARAM_KEYS",
    "Preregistration",
    "REQUIRED_COMPARATOR_FIELDS",
    "arms_fingerprint",
    "check_arms_match",
    "fingerprint",
    "guard",
    "load_preregistration",
]
