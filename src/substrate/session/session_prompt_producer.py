# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The `session_prompt` producer (K263): every session-open prompt source, in one step.

It runs once at session open and emits, in order:

1. `SessionWarning(kind=seed_alone_exceeds)` when the seed and `per_turn` alone pass the driver's
   headroom;
2. one or more `PromptFragment` per source the session names: `role` (precedence 0),
   `bundle_style` (3) and `bundle_methodology` (5), each one fragment per non-empty link of the
   bundle's `extends` chain, ancestor first (session vocabulary § P.2), `parent_context` (30, a
   slice of the parent's record) and `tools_suite` (20, the tool list).

Before K263 each source was its own producer, so a failure stopped that source alone. Here each
source builds its fragments in full before any is yielded; a source that raises yields none, and
the producer records `SessionWarning(kind=fragment_source_failed, source_name=<source>,
detail=<the error>)` and goes on. The tool seam treats a tool's error the same way.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from pathlib import Path
from typing import Any

from .bundles import Bundle, resolve_extends
from ..kernel.errors import describe_error
from substrate.agents.tools.tool import Tool
from substrate.agents.tools.tool_arguments import describe_suite
from .topology import PromptFragment, SessionChanged, SessionWarning
from .context_slice import extract_context_slice
from .environment import render_baseline
from .roles import resolve_role_prompt_with_source
from .vocabulary import (
    HANDOFF_DEFAULT,
    HANDOFF_TEXTS,
    LENGTH_DEFAULT,
    LENGTH_TEXTS,
    TONE_DEFAULT,
    TONE_TEXTS,
    Control,
    HandoffPosition,
    LengthPosition,
    PromptSource,
    SessionWarningKind,
    TonePosition,
)

ROLE_PRECEDENCE = 0
STYLE_PRECEDENCE = 3
CONTROL_PRECEDENCE = 3
BASELINE_PRECEDENCE = 4
MEMORY_PRECEDENCE = 8
MEMORY_INDEX_MAX_LINES = 200
MEMORY_INDEX_MAX_BYTES = 25 * 1024
PER_TURN_PRECEDENCE = 10
METHODOLOGY_PRECEDENCE = 5
TOOLS_SUITE_PRECEDENCE = 20
PARENT_CONTEXT_PRECEDENCE = 30
PARENT_CONTEXT_CAP_BYTES = 64 * 1024

Source = Callable[[], list[PromptFragment]]


def role_fragments(role: str, repo_root: Path | None) -> list[PromptFragment]:
    text, source_path = resolve_role_prompt_with_source(role, repo_root=repo_root)
    if not text:
        return []
    return [
        PromptFragment(
            source=PromptSource.ROLE,
            text=text,
            precedence=ROLE_PRECEDENCE,
            provenance={"role_name": role, "resolved_from": str(source_path)},
        )
    ]


def resolve_chain(bundle_name: str) -> list[Bundle]:
    return resolve_extends(bundle_name)


def bundle_methodology_fragments(bundle: str) -> list[PromptFragment]:
    chain = resolve_chain(bundle)
    out: list[PromptFragment] = []
    for position, entry in enumerate(chain):
        if not entry.methodology:
            continue
        out.append(
            PromptFragment(
                source=PromptSource.BUNDLE_METHODOLOGY,
                text=entry.methodology,
                precedence=METHODOLOGY_PRECEDENCE,
                provenance={"bundle_name": entry.name, "chain_position": position},
            )
        )
    return out


def bundle_style_fragments(bundle: str) -> list[PromptFragment]:
    return [
        PromptFragment(
            source=PromptSource.BUNDLE_STYLE,
            text=entry.style,
            precedence=STYLE_PRECEDENCE,
            provenance={"bundle_name": entry.name, "chain_position": position},
        )
        for position, entry in enumerate(resolve_chain(bundle))
        if entry.style
    ]


def control_fragments(
    length: str, tone: str, handoff: str = HANDOFF_DEFAULT
) -> list[PromptFragment]:
    pairs = (
        (Control.LENGTH, LENGTH_TEXTS.get(LengthPosition(length))),
        (Control.TONE, TONE_TEXTS.get(TonePosition(tone))),
        (Control.HANDOFF, HANDOFF_TEXTS.get(HandoffPosition(handoff))),
    )
    positions = {Control.LENGTH: length, Control.TONE: tone, Control.HANDOFF: handoff}
    return [
        PromptFragment(
            source=PromptSource.CONTROL,
            text=text,
            precedence=CONTROL_PRECEDENCE,
            provenance={"control": str(control), "position": positions[control]},
        )
        for control, text in pairs
        if text
    ]


def resolve_per_turn(per_turn: str, bundle: str | None) -> tuple[str, dict[str, Any]]:
    if per_turn:
        return per_turn, {"from": "manifest"}
    if bundle is None:
        return "", {}
    chain = [entry for entry in resolve_chain(bundle) if entry.per_turn]
    text = "\n\n".join(entry.per_turn for entry in chain)
    return text, {"from": "bundle", "bundles": [entry.name for entry in chain]}


def per_turn_fragments(per_turn: str, bundle: str | None) -> list[PromptFragment]:
    text, provenance = resolve_per_turn(per_turn, bundle)
    if not text:
        return []
    return [
        PromptFragment(
            source=PromptSource.PER_TURN,
            text=text,
            precedence=PER_TURN_PRECEDENCE,
            provenance=provenance,
        )
    ]


def memory_dirs(repo_root: Path | None) -> list[tuple[str, Path]]:
    from substrate.home import substrate_home

    dirs = [("operator", substrate_home() / "memory")]
    if repo_root is not None:
        dirs.append(("repo", repo_root / ".substrate" / "memory"))
    return dirs


def memory_fragments(repo_root: Path | None) -> list[PromptFragment]:
    out: list[PromptFragment] = []
    for scope, directory in memory_dirs(repo_root):
        index = directory / "MEMORY.md"
        if not index.is_file():
            continue
        lines = index.read_text(encoding="utf-8", errors="replace").splitlines()
        kept: list[str] = []
        size = 0
        for line in lines[:MEMORY_INDEX_MAX_LINES]:
            size += len(line.encode("utf-8")) + 1
            if size > MEMORY_INDEX_MAX_BYTES:
                break
            kept.append(line)
        truncated = len(kept) < len(lines)
        label = "the user's memory" if scope == "operator" else "the project's memory"
        text = (
            f"Contents of {index} (the index of {label}; its notes sit beside it):\n\n"
            + "\n".join(kept)
        )
        out.append(
            PromptFragment(
                source=PromptSource.MEMORY,
                text=text,
                precedence=MEMORY_PRECEDENCE,
                provenance={"path": str(index), "lines": len(kept), "truncated": truncated},
            )
        )
    return out


def baseline_fragments(baseline: dict[str, Any]) -> list[PromptFragment]:
    if not baseline:
        return []
    return [
        PromptFragment(
            source=PromptSource.BASELINE,
            text=render_baseline(baseline),
            precedence=BASELINE_PRECEDENCE,
            provenance={"keys": sorted(baseline)},
        )
    ]


def parent_context_fragments(parent_context: dict[str, Any]) -> list[PromptFragment]:
    raw_root = parent_context.get("parent_record_root")
    if raw_root is None:
        return []
    record_root = Path(raw_root)
    seq_range_raw = parent_context.get("parent_seq_range")
    if isinstance(seq_range_raw, (list, tuple)) and len(seq_range_raw) == 2:
        seq_range: tuple[int, int] = (int(seq_range_raw[0]), int(seq_range_raw[1]))
    else:
        seq_range = (0, 2**31)
    kinds_raw = parent_context.get("kinds") or ()
    kinds: tuple[str, ...] = tuple(str(k) for k in kinds_raw)
    cap_bytes = int(parent_context.get("cap_bytes", PARENT_CONTEXT_CAP_BYTES))
    text, elided_count, elided_bytes, single_oversize = extract_context_slice(
        record_root, seq_range, kinds, cap_bytes=cap_bytes
    )
    if not text:
        return []
    return [
        PromptFragment(
            source=PromptSource.PARENT_CONTEXT,
            text=text,
            precedence=PARENT_CONTEXT_PRECEDENCE,
            provenance={
                "parent_record_root": str(record_root),
                "parent_seq_range": [seq_range[0], seq_range[1]],
                "kinds": list(kinds),
                "elided_count": elided_count,
                "elided_bytes": elided_bytes,
                "single_oversize": single_oversize,
            },
        )
    ]


def continued_session_events(continued: dict[str, Any]) -> list[Any]:
    from . import HarnessToolCall, HarnessToolResult, ModelReply, UserMessage
    from .vocabulary import (
        CONTINUED_SLASH_SOURCE,
    )

    events = [e for e in continued.get("turns") or [] if isinstance(e, dict)]
    tool = str((continued.get("provenance") or {}).get("tool", "continued"))
    messages = sum(1 for e in events if e.get("kind") == UserMessage.__name__)
    index = -messages - 1
    out: list[Any] = []
    for event in events:
        kind = event.get("kind")
        payload = event.get("payload") or {}
        if kind == UserMessage.__name__:
            index += 1
            text = str(payload.get("text", ""))
            out.append(
                UserMessage(
                    text=text,
                    turn_index=index,
                    assembled_prompt=text,
                    slash_source=CONTINUED_SLASH_SOURCE,
                )
            )
        elif index < -messages:
            continue
        elif kind == ModelReply.__name__:
            out.append(
                ModelReply(
                    text=str(payload.get("text", "")),
                    stop_reason=str(payload.get("stop_reason", "end_turn")),
                    usage={
                        "model": tool,
                        "prompt_tokens": 0,
                        "completion_tokens": 0,
                        "wall_ms": 0,
                        "estimated": True,
                    },
                    turn_index=index,
                    step=0,
                )
            )
        elif kind == HarnessToolCall.__name__:
            out.append(
                HarnessToolCall(
                    call_id=str(payload.get("call_id", "")),
                    tool=str(payload.get("tool", "?")),
                    args=dict(payload.get("args") or {}),
                    step=0,
                    turn_index=index,
                )
            )
        elif kind == HarnessToolResult.__name__:
            out.append(
                HarnessToolResult(
                    call_id=str(payload.get("call_id", "")),
                    ok=bool(payload.get("ok", True)),
                    output=str(payload.get("output", "")),
                )
            )
    return out


def tools_suite_fragments(tools: dict[str, Tool]) -> list[PromptFragment]:
    if not tools:
        return []
    return [
        PromptFragment(
            source=PromptSource.TOOLS_SUITE,
            text=describe_suite(tools),
            precedence=TOOLS_SUITE_PRECEDENCE,
            provenance={"tool_names": sorted(tools)},
        )
    ]


def session_prompt_sources(
    *,
    role: str | None,
    role_repo_root: Path | None,
    bundle: str | None,
    parent_context: dict[str, Any] | None,
    tools: dict[str, Tool],
    baseline: dict[str, Any] | None = None,
    per_turn: str = "",
    memory: bool = False,
    length: str | None = None,
    tone: str | None = None,
    handoff: str | None = None,
) -> dict[PromptSource, Source]:
    sources: dict[PromptSource, Source] = {}
    if per_turn or bundle is not None:
        sources[PromptSource.PER_TURN] = lambda: per_turn_fragments(per_turn, bundle)
    if role is not None:
        sources[PromptSource.ROLE] = lambda: role_fragments(role, role_repo_root)
    if bundle is not None:
        sources[PromptSource.BUNDLE_METHODOLOGY] = lambda: bundle_methodology_fragments(bundle)
        sources[PromptSource.BUNDLE_STYLE] = lambda: bundle_style_fragments(bundle)
    if length is not None or tone is not None or handoff is not None:
        sources[PromptSource.CONTROL] = lambda: control_fragments(
            length or LENGTH_DEFAULT, tone or TONE_DEFAULT, handoff or HANDOFF_DEFAULT
        )
    if baseline:
        sources[PromptSource.BASELINE] = lambda: baseline_fragments(baseline)
    if memory:
        sources[PromptSource.MEMORY] = lambda: memory_fragments(role_repo_root)
    if parent_context is not None:
        sources[PromptSource.PARENT_CONTEXT] = lambda: parent_context_fragments(parent_context)
    if tools:
        sources[PromptSource.TOOLS_SUITE] = lambda: tools_suite_fragments(tools)
    return sources


def session_prompt_producer_factory(
    *,
    session_id: str,
    sources: dict[PromptSource, Source],
    seed_warning: SessionWarning | None,
    continued_session: dict[str, Any] | None = None,
) -> Callable[[], Any]:

    async def _session_prompt(
        inp: Any,
    ) -> AsyncIterator[Any]:
        change_run = hasattr(inp, "get") and inp.get("changes") is not None
        changes = list(inp.get("changes") or ()) if change_run else []
        only = set(inp.get("only") or ()) if change_run else set()
        generation = inp.get("generation") if hasattr(inp, "get") else None
        for change in changes:
            yield SessionChanged(
                field=str(change["field"]), old=str(change["old"]), new=str(change["new"])
            )
        if seed_warning is not None and not change_run:
            yield seed_warning
        for name, source in sources.items():
            if change_run and str(name) not in only:
                continue
            try:
                fragments = source()
            except Exception as exc:  # noqa: BLE001 — a failed source is recorded, not raised
                yield SessionWarning(
                    session_id=session_id,
                    kind=SessionWarningKind.FRAGMENT_SOURCE_FAILED,
                    seed_tokens=0,
                    driver_context_tokens=0,
                    source_name=str(name),
                    detail=describe_error(exc),
                )
                continue
            if change_run and not fragments:
                fragments = [
                    PromptFragment(
                        source=str(name), text="", precedence=0, provenance={"cleared": True}
                    )
                ]
            for fragment in fragments:
                if generation is not None:
                    fragment = PromptFragment(
                        source=fragment.source,
                        text=fragment.text,
                        precedence=fragment.precedence,
                        provenance={**fragment.provenance, "generation": int(generation)},
                    )
                yield fragment
        if continued_session is not None and not change_run:
            for continued_event in continued_session_events(continued_session):
                yield continued_event

    return lambda: _session_prompt


__all__ = [
    "Source",
    "bundle_methodology_fragments",
    "continued_session_events",
    "baseline_fragments",
    "memory_dirs",
    "memory_fragments",
    "per_turn_fragments",
    "resolve_per_turn",
    "bundle_style_fragments",
    "parent_context_fragments",
    "resolve_chain",
    "role_fragments",
    "session_prompt_producer_factory",
    "session_prompt_sources",
    "tools_suite_fragments",
]
