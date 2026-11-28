# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Shared builder for a `SessionConfig` in tests.

Stage 7 wave A made `session_topology` take one `SessionConfig` (card A1). The test callers hold a
`SessionConfig` instead of spreading keyword arguments, and most of them build the same
deterministic session: a driver named "deterministic", a 4096-token window and an empty seed. Those
three required fields are the common test defaults; `session_config(**overrides)` fills them so a
test names only what it varies — its driver, tools, session id and workspace path (the four required
fields with no common value), and whatever per-turn, turn-limit, bundle, role or language knobs the
test exercises. Every field the call omits falls through to `SessionConfig`'s own default, so the
session is byte-identical to the one the keyword-argument call built.

A test with a bespoke session shape passes `session_topology(config=SessionConfig(...))` directly;
the builder is for the common restating case (sprint 424, card A5)."""

from __future__ import annotations

from typing import Any

from substrate.topologies.session.config import SessionConfig

# The three required `SessionConfig` fields whose value the deterministic-session tests repeat. The
# other four required fields — driver, tools, session_id, workspace_path — are per-test and carry no
# default; every optional field falls through to `SessionConfig`'s own default.
_COMMON: dict[str, Any] = {
    "driver_name": "deterministic",
    "driver_context_tokens": 4096,
    "seed": "",
}


def session_config(**overrides: Any) -> SessionConfig:
    """Return a `SessionConfig` carrying the common deterministic-session defaults for
    `driver_name`, `driver_context_tokens` and `seed`. Any override replaces the matching default;
    the test passes its own `driver`, `tools`, `session_id` and `workspace_path`, which have no
    default, and names any optional field it varies."""
    return SessionConfig(**{**_COMMON, **overrides})
