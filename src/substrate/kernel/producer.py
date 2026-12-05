# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Producer, Body, ContextBody, Embedded — the authoring surface for a Producer declaration
(r4:907). Split out of declaration.py in stage 12. The composition-adjacent `Embedded.of`
imports `EmbeddedSubstrate` and `ExportRule` function-local to avoid pulling
`substrate.composition` into kernel module-load time."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Protocol, TYPE_CHECKING

from .constants import ProducerKind, _kebab

if TYPE_CHECKING:
    from .topology import Budget


# An async-generator function matches this Protocol structurally. `/` makes `input` positional so
# a body named with a different parameter name still fits. The body yields the payload Structs the
# Bus wraps into Events; it does not yield Events.
class Body[In, Out](Protocol):
    def __call__(self, input: In, /) -> AsyncIterator[Out]: ...


class ContextBody[In, Out](Protocol):
    """A body that needs the run itself (ContextVars / lifecycle); accepted by ``Producer``
    beside ``Body``."""

    def __call__(self, input: In, run: Any, /) -> AsyncIterator[Out]: ...


@dataclass(frozen=True)
class Producer[In, Out]:
    """A Producer declared from its typed body. The kind on the wire is derived from the body
    function's name (leading underscore dropped), with ``key`` appended for N copies, unless
    ``name`` pins it to a closed enum (a contract on the record)."""

    body: Body[In, Out]
    emits: tuple[type[Out], ...]
    key: object = None
    deterministic: bool = False
    name: StrEnum | None = None
    namespace: str | None = None
    state: Callable[[], Body[In, Out]] | None = None
    budget: Budget | None = None
    author_version: str | None = None
    schema_version: int = 1

    @property
    def kind(self) -> ProducerKind:
        if self.name is not None:
            base = self.name.value
        else:
            raw = getattr(self.body, "__name__", type(self.body).__name__)
            base = _kebab(raw.lstrip("_"))
            if self.key is not None:
                base = f"{base}-{self.key}"
        return ProducerKind(base if self.namespace is None else f"{self.namespace}-{base}")


@dataclass(frozen=True, kw_only=True)
class Embedded[In, Out](Producer[In, Out]):
    """A Producer whose body runs an inner substrate and exports only the mapped inner kinds
    onto the outer bus. `EmbeddedSubstrate` lives in substrate.composition; the import is
    function-local so kernel's module-load does not pull composition in."""

    substrate: Any  # EmbeddedSubstrate, imported function-local in `.of`

    @classmethod
    def of(
        cls,
        topology: Any,
        emits: tuple[type[Out], ...],
        *,
        exports: Mapping[type, Any] | None = None,
        default_export: Any = None,
        inner_poll_ms: int = 5,
        key: object = None,
        deterministic: bool = False,
        name: StrEnum | None = None,
        namespace: str | None = None,
        budget: Budget | None = None,
        author_version: str | None = None,
        schema_version: int = 1,
    ) -> Embedded[In, Out]:
        from substrate.composition import EmbeddedSubstrate

        sub = EmbeddedSubstrate(topology, exports or {}, default_export, inner_poll_ms)
        return cls(
            body=sub.start(),
            emits=emits,
            key=key,
            deterministic=deterministic,
            name=name,
            namespace=namespace,
            budget=budget,
            author_version=author_version,
            schema_version=schema_version,
            substrate=sub,
        )
