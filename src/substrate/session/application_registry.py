# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Application registry — scan `applications/*.manifest.toml` at daemon boot.

the tech spec locks the flat manifest shape: one
`<name>.manifest.toml` next to each application module, parsed at boot,
served by the daemon at `GET /api/applications`. The daemon reads the
`[inputs]` schema at `POST /api/topology/<name>/run` and resolves each
`<role>_model` value into a Responder via the same registry
`_agent_models` uses (spec line 1038).

`load_manifests()` returns `{name: ApplicationSpec}`. An empty
applications directory returns `{}` — a fresh install has no crash
surface. A malformed manifest raises `ManifestError` naming the file
and the parse failure; the daemon catches and logs, then boots without
that entry.
"""

from __future__ import annotations

import tomllib
from enum import StrEnum
from importlib.resources import as_file, files
from pathlib import Path
from typing import Any

from msgspec import Struct


class SlotKind(StrEnum):
    PROSE = "prose"
    LINE = "line"
    BOOL = "bool"
    INT = "int"
    CHOICE = "choice"


class ApplicationRuns(StrEnum):
    ONE_SHOT = "one-shot"
    SESSION = "session"
    SESSION_COMPOSITE = "session_composite"


class ManifestError(Exception):
    def __init__(self, path: Path, cause: str) -> None:
        super().__init__(f"application manifest at {path}: {cause}")
        self.path = path
        self.cause = cause


class SlotSpec(Struct, frozen=True):
    kind: str
    required: bool = False
    default: Any = None
    choices: tuple[str, ...] = ()


def _parse_slot_spec(raw: Any, slot_name: str, path: Path) -> SlotSpec:
    if not isinstance(raw, dict):
        raise ManifestError(path, f"[slots].{slot_name} must be a table")
    kind = str(raw.get("kind", "prose"))
    try:
        kind_enum = SlotKind(kind)
    except ValueError as exc:
        raise ManifestError(
            path,
            f"[slots].{slot_name}.kind must be one of {[k.value for k in SlotKind]}; got {kind!r}",
        ) from exc
    choices_raw = raw.get("choices") or ()
    if kind_enum is SlotKind.CHOICE and not choices_raw:
        raise ManifestError(path, f"[slots].{slot_name}: kind='choice' requires `choices`")
    return SlotSpec(
        kind=kind,
        required=bool(raw.get("required", False)),
        default=raw.get("default"),
        choices=tuple(str(v) for v in choices_raw)
        if isinstance(choices_raw, (list, tuple))
        else (),
    )


class ApplicationSpec(Struct, frozen=True):
    name: str
    description: str
    runs: str
    inputs_schema: dict[str, Any]
    output_kind: str
    default_bundle: str | None
    slots: dict[str, "SlotSpec"]


_REQUIRED_TOP_LEVEL_KEYS = frozenset({"name", "description", "runs"})


def _parse_one(path: Path) -> ApplicationSpec:
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        raise ManifestError(path, f"TOML parse failed: {exc}") from exc
    except OSError as exc:
        raise ManifestError(path, f"could not read: {exc}") from exc
    missing = _REQUIRED_TOP_LEVEL_KEYS - set(raw)
    if missing:
        raise ManifestError(path, f"missing top-level keys: {sorted(missing)}")
    name = raw["name"]
    if not isinstance(name, str) or not name:
        raise ManifestError(path, "`name` must be a non-empty string")
    runs = raw["runs"]
    try:
        ApplicationRuns(runs)
    except ValueError as exc:
        raise ManifestError(
            path,
            f"`runs` must be one of {[r.value for r in ApplicationRuns]}; got {runs!r}",
        ) from exc
    inputs_schema = raw.get("inputs", {})
    if not isinstance(inputs_schema, dict):
        raise ManifestError(path, "`[inputs]` must be a table")
    output_block = raw.get("output", {})
    if not isinstance(output_block, dict):
        raise ManifestError(path, "`[output]` must be a table")
    output_kind = str(output_block.get("kind", "text"))
    default_bundle = raw.get("default_bundle")
    if default_bundle is not None and not isinstance(default_bundle, str):
        raise ManifestError(path, "`default_bundle` must be a string or absent")
    slots_raw = raw.get("slots", {})
    if not isinstance(slots_raw, dict):
        raise ManifestError(path, "`[slots]` must be a table")
    slots = {name: _parse_slot_spec(spec, name, path) for name, spec in slots_raw.items()}
    return ApplicationSpec(
        name=name,
        description=str(raw["description"]),
        runs=runs,
        inputs_schema=inputs_schema,
        output_kind=output_kind,
        default_bundle=default_bundle,
        slots=slots,
    )


def load_manifests(
    root: Path | None = None, *, on_error: str = "skip"
) -> dict[str, ApplicationSpec]:
    if root is None:
        package_root = files("substrate.topologies.applications")
        with as_file(package_root) as materialised:
            return _scan(Path(materialised), on_error=on_error)
    return _scan(root, on_error=on_error)


def _scan(root: Path, *, on_error: str) -> dict[str, ApplicationSpec]:
    specs: dict[str, ApplicationSpec] = {}
    if not root.is_dir():
        return specs
    for manifest_path in sorted(root.glob("*.manifest.toml")):
        try:
            spec = _parse_one(manifest_path)
        except ManifestError:
            if on_error == "raise":
                raise
            continue
        specs[spec.name] = spec
    return specs


def spec_to_wire(spec: ApplicationSpec) -> dict[str, Any]:
    return {
        "name": spec.name,
        "description": spec.description,
        "runs": spec.runs,
        "inputs_schema": spec.inputs_schema,
        "output_kind": spec.output_kind,
    }


__all__ = [
    "ApplicationRuns",
    "ApplicationSpec",
    "ManifestError",
    "SlotKind",
    "SlotSpec",
    "load_manifests",
    "spec_to_wire",
]
