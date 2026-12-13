# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Bundled application topologies (Phase 2 — the runtime made visible).

Each topology is a small, self-contained demonstration built ONLY on the public
`substrate.api` surface (the same surface a third-party topology author has). They are
dual-mode like the §8 reference topologies: a CI mode with deterministic stand-in
Producers (proves the wiring, runs every commit, no network) and a walkthrough mode with
real local LLMs (proves the claim). The model seam is `substrate.agents` (the `Responder`
implementations); the `Responder` protocol is public as `substrate.Responder`.

Sprint 140 formalizes a registry + entry-point discovery; until then, import topologies
directly (e.g. `from substrate.agents.patterns.code_review import code_review_topology`).

Bundled topology registry — makes `substrate run --topology <name>` work (review #16).

The CLI advertises `--topology <name>` and an error that names a registry, but the registry
ships empty, so a newcomer hits a dead end. This module populates it with CI-default (no-network,
deterministic) configs of the bundled topologies; `cli._load_topology` imports this module
DYNAMICALLY on a `--topology` lookup, so the CLI's static import surface stays substrate.api-only
(F-API-6 — import-linter checks static imports, not a runtime importlib call).

CI defaults run anywhere with no Ollama and produce a replayable record (tail / replay / inspect
all work). The richer real-LLM walkthrough is a separate path (the demo's `walkthrough=True`).
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from substrate.kernel.registration import register_topology
from ..agents.deterministic_responder import DeterministicResponder
from ..kernel.topology import Topology
from .adversarial_pair import adversarial_pair_topology
from ..agents.patterns.code_review import DEFAULT_ROLES, code_review_topology
from .debate import debate_topology
from .game_of_life import game_of_life_topology, glider
from .intel_asymmetry import intel_asymmetry_topology
from .natural_conversation import natural_conversation_topology
from .pair_coding import pair_coding_topology
from .prisoners_dilemma import prisoners_dilemma_topology
from .recursive_decomposition import recursive_decomposition_topology


_Topo = Topology


def _code_review() -> _Topo:
    return code_review_topology(
        "def f(x):\n    return x / 0\n",
        responders={r: DeterministicResponder(seed=i) for i, r in enumerate(DEFAULT_ROLES)},
        judge=DeterministicResponder(seed=99),
        quorum=3,
        slow_roles=frozenset({"correctness", "clarity"}),
        linger_seconds=0.5,
    )


def _pair_coding() -> _Topo:
    return pair_coding_topology(
        "write solve()",
        driver_model=DeterministicResponder(seed=1),
        navigator_model=DeterministicResponder(seed=2),
        chunks=["def solve(x):\n", "    y = x + 1\n", "    return y\n"],
    )


def _recursive() -> _Topo:
    return recursive_decomposition_topology(
        "build a feature", solver_model=DeterministicResponder(seed=3), max_depth=2, fanout=2
    )


BUNDLED: dict[str, Callable[[], _Topo]] = {
    "code_review": _code_review,
    "pair_coding_chunked": _pair_coding,
    "recursive_decomposition": _recursive,
    "debate": debate_topology,
    "prisoners_dilemma": prisoners_dilemma_topology,
    "intel_asymmetry": intel_asymmetry_topology,
    "natural_conversation": lambda: natural_conversation_topology(instruments=True),
    "natural_conversation_bare": lambda: natural_conversation_topology(instruments=False),
    "adversarial_pair": adversarial_pair_topology,
    "game_of_life": game_of_life_topology,
    "game_of_life_glider": lambda: game_of_life_topology(initial=glider(), generations=4),
}

_KEY_TO_RECORD_DIR: dict[str, str] = {"pair_coding_chunked": "pair_coding"}

_registered = False


def register_all() -> None:
    global _registered
    if _registered:
        return
    for name, factory in BUNDLED.items():
        register_topology(name, factory())
    _registered = True


def names() -> list[str]:
    return sorted(BUNDLED)


def record_path(name: str) -> Path:
    if name == "code_review":
        patterns = Path(__file__).resolve().parent.parent / "agents" / "patterns"
        return patterns / "code_review" / "records" / "ci_mode.record"
    directory = _KEY_TO_RECORD_DIR.get(name, name)
    return Path(__file__).resolve().parent / directory / "records" / "ci_mode.record"
