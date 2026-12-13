# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Where the tool-schema fixture of sprint 437 lies, for the tests that compare schemas with it."""

from __future__ import annotations

from pathlib import Path

GOLDEN_SCHEMAS = Path(__file__).resolve().parent.parent / "fixtures" / "tool_schemas_437.json"
