# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""substrate.models — the driver names the daemon dispatches on (`DriverFamily`, `DriverParamKey`).

The model adapters (`DeterministicResponder`, `OllamaResponder`, `CommandLineResponder`, the
rate-limit and capability names) live in `substrate.agents`; each is imported from the module that
defines it.
"""

from __future__ import annotations

from enum import StrEnum


class DriverFamily(StrEnum):
    DETERMINISTIC = "deterministic"
    OLLAMA = "ollama"


class DriverParamKey(StrEnum):
    THINK = "think"
    MAX_TOKENS = "max_tokens"
    NUM_CTX = "num_ctx"
    TIMEOUT = "timeout"
    DRIVER_VERSION = "driver_version"
    CACHE_LAYOUT = "cache_layout"
    SCRIPT = "script"
    REASONING_EFFORT = "reasoning_effort"


__all__ = [
    "DriverFamily",
    "DriverParamKey",
]
