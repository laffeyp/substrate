# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Bundle loader + extends chain + seed assembler — piece H.

The tech spec lays the on-disk shape at `~/.substrate/bundles/<name>/`:
five prose slot files (or slot folders), a `corpus/` directory, and a
`bundle.toml` metadata + composition block. This module loads a bundle,
resolves its `extends` chain via C3 linearisation, and assembles the
seed string a session opens with.

Sprint 229 ships the loader + extends + assembler. Sprint 230 ships
slot declaration + binding + fallback (a separate concept — the
per-topology manifest's `[slots]` block picks values from the bundle
loaded here). Sprint 231 ships the five default bundles. Sprint 232
ships the Mad Lib wizard on top of the shape here declares.
"""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

from msgspec import Struct

from .naming import check_path_component


class BundleError(Exception):
    pass


class BundleNotFoundError(BundleError):
    pass


class BundleShapeError(BundleError):
    pass


class BundleCycleError(BundleError):
    pass


class BundleChainTooDeepError(BundleError):
    pass


_MAX_EXTENDS_DEPTH = 8
_PROSE_SLOTS: tuple[str, ...] = ("methodology", "style", "per_turn")

LEGACY_BUNDLE_NAMES: dict[str, str] = {"session": "harness", "standard-small": "standard-low"}

_SHIPPED_SESSION_BUNDLES = Path(__file__).parent / "bundles"
_SHIPPED_APPLICATION_BUNDLES = Path(__file__).parent.parent / "topologies" / "applications"


def _default_bundles_root() -> Path:
    from substrate.home import substrate_home

    substrate_home = substrate_home

    return substrate_home() / "bundles"


def _bundles_root(override: Path | None) -> Path:
    return override if override is not None else _default_bundles_root()


def _shipped_bundle_dir(name: str) -> Path | None:
    candidate = _SHIPPED_SESSION_BUNDLES / name
    if candidate.is_dir():
        return candidate
    candidate = _SHIPPED_APPLICATION_BUNDLES / f"{name}.bundle"
    return candidate if candidate.is_dir() else None


class Bundle(Struct, frozen=True):
    name: str
    description: str
    schema_version: int
    extends: tuple[str, ...]
    methodology: str
    style: str
    per_turn: str
    corpus_paths: tuple[str, ...]
    retrieval_kind: str
    tools_enabled: tuple[str, ...]


def _read_prose_slot(bundle_dir: Path, slot_name: str) -> str:
    slot_dashed = slot_name.replace("_", "-")
    candidates = [
        bundle_dir / f"{slot_name}.md",
        bundle_dir / f"{slot_dashed}.md",
    ]
    folder_candidates = [
        bundle_dir / slot_name,
        bundle_dir / slot_dashed,
    ]
    file_hit = next((path for path in candidates if path.is_file()), None)
    folder_hit = next((path for path in folder_candidates if path.is_dir()), None)
    if file_hit is not None and folder_hit is not None:
        raise BundleShapeError(
            f"bundle at {bundle_dir}: both {file_hit.name} and {folder_hit.name}/ "
            f"exist at the {slot_name!r} slot; pick one — the resolver refuses to guess."
        )
    if file_hit is not None:
        return file_hit.read_text(encoding="utf-8").rstrip("\n")
    if folder_hit is not None:
        parts = [
            path.read_text(encoding="utf-8").rstrip("\n")
            for path in sorted(folder_hit.glob("*.md"))
        ]
        return "\n\n---\n\n".join(parts)
    return ""


def load_bundle(
    name: str, *, bundles_root: Path | None = None, shipped_fallback: bool | None = None
) -> Bundle:
    check_path_component("bundle", name)
    if shipped_fallback is None:
        shipped_fallback = bundles_root is None
    root = _bundles_root(bundles_root)
    if not (root / name).is_dir():
        name = LEGACY_BUNDLE_NAMES.get(name, name)
    bundle_dir = root / name
    if not bundle_dir.is_dir():
        if shipped_fallback:
            shipped = _shipped_bundle_dir(name)
            if shipped is not None:
                bundle_dir = shipped
        if not bundle_dir.is_dir():
            raise BundleNotFoundError(f"no bundle at {bundle_dir}")
    toml_path = bundle_dir / "bundle.toml"
    if not toml_path.is_file():
        raise BundleError(f"bundle at {bundle_dir}: missing bundle.toml")
    raw = tomllib.loads(toml_path.read_text(encoding="utf-8"))
    bundle_block = raw.get("bundle")
    metadata: dict[str, Any] = bundle_block if isinstance(bundle_block, dict) else {}
    bundle_name = str(metadata.get("name") or raw.get("name") or name)
    description = str(metadata.get("description") or raw.get("description") or "")
    schema_version = int(metadata.get("schema_version") or raw.get("schema_version") or 1)
    extends_raw = metadata.get("extends") or raw.get("extends") or ()
    if not isinstance(extends_raw, (list, tuple)):
        raise BundleError(
            f"bundle at {bundle_dir}: `extends` must be a list of bundle names; "
            f"got {type(extends_raw).__name__}"
        )
    extends = tuple(str(entry) for entry in extends_raw)

    corpus_block = raw.get("corpus") or {}
    corpus_paths_raw = (corpus_block.get("paths") if isinstance(corpus_block, dict) else None) or ()
    if not isinstance(corpus_paths_raw, (list, tuple)):
        raise BundleError(
            f"bundle at {bundle_dir}: `[corpus].paths` must be a list; "
            f"got {type(corpus_paths_raw).__name__}"
        )
    corpus_paths = tuple(str(bundle_dir / path) for path in corpus_paths_raw)

    retrieval_block = raw.get("retrieval") or {}
    retrieval_kind = str(
        retrieval_block.get("kind") if isinstance(retrieval_block, dict) else "none"
    )

    tools_block = raw.get("tools") or {}
    tools_raw = tools_block.get("enabled") if isinstance(tools_block, dict) else None
    if tools_raw is None:
        tools_enabled: tuple[str, ...] = ()
    elif isinstance(tools_raw, (list, tuple)):
        tools_enabled = tuple(str(name) for name in tools_raw)
    else:
        raise BundleError(
            f"bundle at {bundle_dir}: `[tools].enabled` must be a list; "
            f"got {type(tools_raw).__name__}"
        )

    return Bundle(
        name=bundle_name,
        description=description,
        schema_version=schema_version,
        extends=extends,
        methodology=_read_prose_slot(bundle_dir, "methodology"),
        style=_read_prose_slot(bundle_dir, "style") or _read_prose_slot(bundle_dir, "personality"),
        per_turn=_read_prose_slot(bundle_dir, "per_turn"),
        corpus_paths=corpus_paths,
        retrieval_kind=retrieval_kind,
        tools_enabled=tools_enabled,
    )


def _c3_linearise(
    name: str, bundles_root: Path, seen: dict[str, Bundle], path: list[str]
) -> list[Bundle]:
    if name not in seen and not (bundles_root / name).is_dir():
        name = LEGACY_BUNDLE_NAMES.get(name, name)
    if name in path:
        cycle = " -> ".join(path[path.index(name) :] + [name])
        raise BundleCycleError(f"bundle extends cycle: {cycle}")
    if len(path) >= _MAX_EXTENDS_DEPTH:
        raise BundleChainTooDeepError(
            f"bundle extends chain nests deeper than {_MAX_EXTENDS_DEPTH}: "
            f"{' -> '.join([*path, name])}"
        )
    bundle = seen.get(name)
    if bundle is None:
        bundle = load_bundle(name, bundles_root=bundles_root, shipped_fallback=True)
        seen[name] = bundle
    ordered: list[Bundle] = []
    for parent_name in bundle.extends:
        for ancestor in _c3_linearise(parent_name, bundles_root, seen, [*path, name]):
            if ancestor.name not in {existing.name for existing in ordered}:
                ordered.append(ancestor)
    ordered.append(bundle)
    return ordered


def list_bundles(bundles_root: Path | None = None) -> list[Bundle]:
    shipped: set[str] = set()
    if _SHIPPED_SESSION_BUNDLES.is_dir():
        for child in _SHIPPED_SESSION_BUNDLES.iterdir():
            if child.is_dir() and (child / "bundle.toml").is_file():
                shipped.add(child.name)
    apps_dir = _SHIPPED_APPLICATION_BUNDLES
    if apps_dir.is_dir():
        for child in apps_dir.iterdir():
            if (
                child.is_dir()
                and child.name.endswith(".bundle")
                and (child / "bundle.toml").is_file()
            ):
                shipped.add(child.name[: -len(".bundle")])
    user: set[str] = set()
    user_root = _bundles_root(bundles_root)
    if user_root.is_dir():
        for child in user_root.iterdir():
            if child.is_dir() and (child / "bundle.toml").is_file():
                user.add(child.name)
    bundles: list[Bundle] = []
    for name in sorted(shipped | user):
        source_root: Path | None = bundles_root if name in user else None
        try:
            bundles.append(load_bundle(name, bundles_root=source_root))
        except (BundleNotFoundError, BundleShapeError):
            continue
    return bundles


def resolve_extends(name: str, *, bundles_root: Path | None = None) -> list[Bundle]:
    root = _bundles_root(bundles_root)
    return _c3_linearise(name, root, seen={}, path=[])


__all__ = [
    "LEGACY_BUNDLE_NAMES",
    "Bundle",
    "BundleChainTooDeepError",
    "BundleCycleError",
    "BundleError",
    "BundleNotFoundError",
    "BundleShapeError",
    "list_bundles",
    "load_bundle",
    "resolve_extends",
]
