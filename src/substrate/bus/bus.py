# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Bus, the part that joins the Producers of a Topology to its Views, Triggers and Routes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from ..trigger.firing import Firing
from .open_bus import OpenBus

if TYPE_CHECKING:
    from ..producer.producer import Producer
    from ..record.record_writer import RecordWriter
    from ..record.sidecar import DiagnosticSidecar
    from ..route import Route
    from ..trigger import Trigger
    from ..view.view import View


@dataclass(frozen=True)
class Bus:
    producers: tuple[Producer[Any, Any], ...]
    views: tuple[View[Any], ...] = ()
    triggers: tuple[Trigger[Any, Any], ...] = ()
    routes: tuple[Route[Any, Any], ...] = ()

    def open(
        self,
        record: RecordWriter,
        *,
        admission: int,
        budget_us: int,
        hysteresis_k: int,
        diagnostics: DiagnosticSidecar | None = None,
    ) -> OpenBus:
        firings = [
            Firing(
                trigger,
                record,
                budget_us=budget_us,
                hysteresis_k=hysteresis_k,
                diagnostics=diagnostics,
            )
            for trigger in self.triggers
        ]
        return OpenBus(
            record,
            producers=self.producers,
            views=self.views,
            routes=self.routes,
            firings=firings,
            admission=admission,
        )
