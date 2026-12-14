# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Trigger declarations, firing policies, and typed evaluation context."""

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..predicate.definition import Predicate as Predicate
    from .context import Ctx as Ctx
    from .definition import (
        Cooldown as Cooldown,
        FiringPolicy as FiringPolicy,
        Logical as Logical,
        Once as Once,
        PerEvent as PerEvent,
        PerKey as PerKey,
        Trigger as Trigger,
        WallClock as WallClock,
        WhileTrue as WhileTrue,
    )

__all__ = [
    "Trigger",
    "Ctx",
    "Predicate",
    "Once",
    "PerEvent",
    "PerKey",
    "WhileTrue",
    "Logical",
    "WallClock",
    "Cooldown",
    "FiringPolicy",
]


def __getattr__(name: str) -> Any:
    if name not in __all__:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    if name == "Predicate":
        from ..predicate.definition import Predicate

        value: Any = Predicate
    elif name == "Ctx":
        from .context import Ctx

        value = Ctx
    else:
        from . import definition

        value = getattr(definition, name)
    globals()[name] = value
    return value
