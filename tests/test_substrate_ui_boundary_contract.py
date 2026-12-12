# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The substrate-ui import-boundary contract.

substrate-ui funnels every substrate name it uses through one module,
`substrate-ui/substrate_boundary.py`. This test holds the committed copy of the
names that module imports (`substrate_ui_boundary_names.BOUNDARY_NAMES`) and
asserts substrate still provides each one under its path, so the first stage of
the import-boundary refactor that would drop or rename a name substrate-ui needs
fails substrate's own gate — here — before it reaches substrate-ui.

The test reads the committed list only; it never imports across the repo
boundary into substrate-ui at run time. For each `(path, name)` it does the
equivalent of `from <path> import <name>`: import the module, and require the
name to be present as an attribute (importing it as a submodule first when it is
one, since a not-yet-loaded submodule is not bound on its parent).
"""

from __future__ import annotations

import importlib

import pytest

from tests.substrate_ui_boundary_names import BOUNDARY_NAMES


def _resolves(path: str, name: str) -> bool:
    """True when `from <path> import <name>` would succeed today.

    Mirrors Python's from-import: a plain attribute resolves directly; a
    submodule that nothing has imported yet is not an attribute until it is
    imported, so try that before giving up.
    """
    module = importlib.import_module(path)
    if hasattr(module, name):
        return True
    try:
        importlib.import_module(f"{path}.{name}")
    except ImportError:
        return False
    return hasattr(module, name)


def test_boundary_list_is_the_expected_shape() -> None:
    """The committed contract's size is pinned, so a dropped or added name is a deliberate edit."""
    assert len(BOUNDARY_NAMES) == 117
    assert len(set(BOUNDARY_NAMES)) == 117
    assert len({path for path, _ in BOUNDARY_NAMES}) == 45


@pytest.mark.parametrize(("path", "name"), BOUNDARY_NAMES, ids=lambda v: str(v))
def test_substrate_provides_boundary_name(path: str, name: str) -> None:
    """substrate still exposes every name substrate-ui's boundary imports."""
    assert _resolves(path, name), (
        f"substrate no longer provides '{name}' at '{path}': "
        f"`from {path} import {name}` fails. substrate-ui's import boundary "
        f"(substrate_boundary.py) depends on it; restore the name or update the "
        f"boundary and this committed contract together."
    )
