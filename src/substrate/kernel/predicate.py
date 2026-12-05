# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`Predicate[E]` — the type a Trigger's `when` accepts (r4:909).

The combinators that build predicates (``completed``, ``count_at_least``, etc.) live at
top-level ``substrate.predicates`` per r4:923. This file keeps only the type alias so a
caller can annotate its own ``when`` callback with ``Predicate[E]`` without reaching
into ``kernel.trigger`` (which imports this file, not the other way).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .trigger import Ctx

# PEP 695 type statement: the RHS is lazily evaluated, so the forward reference to
# Ctx (defined in kernel.trigger, which imports THIS module) resolves at access time
# rather than at module load. The TYPE_CHECKING import above feeds mypy.
type Predicate[E] = Callable[["Ctx[E]"], bool]
