# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 238 — tests for `substrate.session.bundles.list_bundles`."""

from __future__ import annotations

from pathlib import Path

from substrate.session.bundles import Bundle, list_bundles


def test_list_bundles_enumerates_shipped_defaults(tmp_path: Path) -> None:
    result = list_bundles(bundles_root=tmp_path)
    names = [b.name for b in result]
    assert "harness" in names, f"shipped harness bundle missing; got {names}"
    non_session = [n for n in names if n != "harness"]
    assert non_session, f"no shipped application bundles enumerated; got {names}"


def test_list_bundles_returns_sorted(tmp_path: Path) -> None:
    result = list_bundles(bundles_root=tmp_path)
    names = [b.name for b in result]
    assert names == sorted(names), f"list_bundles must return sorted; got {names}"


def test_list_bundles_yields_bundle_structs(tmp_path: Path) -> None:
    result = list_bundles(bundles_root=tmp_path)
    for entry in result:
        assert isinstance(entry, Bundle), f"expected Bundle, got {type(entry).__name__}"
        assert entry.name, "Bundle.name must be non-empty"
        assert isinstance(entry.description, str)


def test_list_bundles_missing_user_root_returns_shipped_only(tmp_path: Path) -> None:
    missing = tmp_path / "does-not-exist"
    result = list_bundles(bundles_root=missing)
    assert result, "expected shipped bundles even with a missing user root"
    assert all(isinstance(b, Bundle) for b in result)


def test_list_bundles_user_bundle_shadows_shipped(tmp_path: Path) -> None:
    user_session = tmp_path / "session"
    user_session.mkdir()
    (user_session / "bundle.toml").write_text(
        '[bundle]\nname = "session"\ndescription = "user override"\nschema_version = 1\n'
        "extends = []\n\n"
        "[corpus]\npaths = []\n\n"
        '[retrieval]\nkind = "none"\n\n'
        "[tools]\nenabled = []\n"
    )
    (user_session / "methodology.md").write_text("user methodology")
    result = list_bundles(bundles_root=tmp_path)
    session_entries = [b for b in result if b.name == "session"]
    assert len(session_entries) == 1, f"expected one session entry, got {len(session_entries)}"
    assert session_entries[0].description == "user override", (
        "user bundle must shadow shipped default; got description "
        f"{session_entries[0].description!r}"
    )
