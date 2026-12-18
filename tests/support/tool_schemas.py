# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Names the tool-schema fixture file that the tool tests compare schemas with."""

from __future__ import annotations

from pathlib import Path

GOLDEN_SCHEMAS = Path(__file__).resolve().parent.parent / "fixtures" / "tool_schemas_437.json"
