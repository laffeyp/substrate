# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Compatibility shim. The bundled-topology registry now lives at `substrate.topologies`
(sprint 517, stage 12). This module re-exports its public and private surface so existing
`from substrate.topologies.bundled import X` and `from substrate.topologies import bundled`
consumers keep working; new code uses `substrate.topologies` directly."""

from . import (  # noqa: F401
    BUNDLED,
    _best_of_n_verified_ci,
    _code_review,
    _daily_ci,
    _fanout_review_ci,
    _has_answer_six,
    _pair_coding,
    _recursive,
    _research_sweep_ci,
    names,
    record_path,
    register_all,
)

__all__ = [
    "BUNDLED",
    "_best_of_n_verified_ci",
    "_code_review",
    "_daily_ci",
    "_fanout_review_ci",
    "_has_answer_six",
    "_pair_coding",
    "_recursive",
    "_research_sweep_ci",
    "names",
    "record_path",
    "register_all",
]
