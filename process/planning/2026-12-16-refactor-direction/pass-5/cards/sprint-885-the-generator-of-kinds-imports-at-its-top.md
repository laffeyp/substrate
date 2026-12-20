---
id: 885
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 885 — the generator of kinds imports at its top

*Committed in substrate-ui.*

## scope

`gen_kinds.py` imports what it writes about at the top of the module, writes the head of a file and an enum's object in one place each, and its description tells no history. The four files it generates do not change by a byte.

## prerequisites

- 443, 452, 453 (leave the names it imports), 463, 551–583, 601, 821, 851

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/generate/gen_kinds.py`, as card 851 leaves it
- `src/renderer/vocabulary/envelope_kinds.gen.ts`, `statuses.gen.ts`, `controls.gen.ts`, `language_measures.gen.ts`
- `tests/test_envelope_kinds_generated_096.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The four generated files are the same, byte for byte.
- `gen_kinds.py` writes them and names each on standard output; `--check` writes nothing, names each stale file on standard error and returns 1.
- `OUT`, `STATUS_OUT`, `CONTROLS_OUT`, `LANGUAGE_OUT`, `session_kinds`, `render`, `render_statuses`, `render_controls` and `render_language_measures` keep their names, which the tests use.

## artifact contract

### Files created

- none

### Files modified

- `scripts/generate/gen_kinds.py`

### Edits

1. **`scripts/generate/gen_kinds.py`**, the whole file below its two license lines. New:

```python
"""Generate the window's lists of kinds, statuses, controls and language measures from their homes.

The kinds come from the parts of the session's own Topology:

  - every event type a Producer declares,
  - every kind a Trigger or View listens to,
  - the same for a run session,
  - every lifecycle kind in `substrate.LIFECYCLE_KINDS`,
  - the kinds that end a turn, and those that older session records carry.

Usage, from the root of the repository:
  uv run --project . python scripts/generate/gen_kinds.py          # write the files
  uv run --project . python scripts/generate/gen_kinds.py --check  # exit 1 if one is stale
"""

from __future__ import annotations

import json
import sys
import warnings
from collections import Counter
from enum import Enum
from pathlib import Path

from substrate import LIFECYCLE_KINDS
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_tools.background_tasks import TaskStatus

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from topologies.session.build_and_review_runs.run_specification import RunSpec
from topologies.session.configuration import SessionConfig
from topologies.session.events import LEGACY_SESSION_KINDS, TURN_END_KINDS
from topologies.session.language_analysis import settings as language_settings
from topologies.session.language_analysis.text_measurement import catalog as language_catalog
from topologies.session.language_analysis.text_measurement import drift as language_drift
from topologies.session.prompt_assembly.guidance_bundles.guidance_level import LEVEL_BUNDLES
from topologies.session.session_management.session_catalog.manifest import SessionStatus
from topologies.session.session_vocabulary.controls import (
    HANDOFF_DEFAULT,
    LANGUAGE_INTENTS,
    LENGTH_DEFAULT,
    TONE_DEFAULT,
    HandoffPosition,
    LengthPosition,
    TonePosition,
)
from topologies.session.topology import SessionTopology

VOCABULARY = Path(__file__).resolve().parents[2] / "src" / "renderer" / "vocabulary"
OUT = VOCABULARY / "envelope_kinds.gen.ts"
STATUS_OUT = VOCABULARY / "statuses.gen.ts"
CONTROLS_OUT = VOCABULARY / "controls.gen.ts"
LANGUAGE_OUT = VOCABULARY / "language_measures.gen.ts"


def scripted_session(run: RunSpec | None) -> SessionTopology:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return SessionTopology(
            config=SessionConfig(
                driver=DeterministicResponder(0),
                driver_name="deterministic",
                driver_context_tokens=32768,
                seed="",
                tools={},
                session_id="s_generator",
                workspace_path="/nonexistent",
                bundle="session",
                language=True,
                run=run,
            )
        )


def kinds_of(topology: SessionTopology) -> set[str]:
    declared = {event.__name__ for producer in topology.producers for event in producer.emits}
    listeners = (*topology.triggers, *topology.views)
    return declared.union(*(listener.kinds for listener in listeners))


def session_kinds() -> set[str]:
    run = RunSpec(worktree=Path("/nonexistent"), base="", first_message="x")
    return (
        kinds_of(scripted_session(None))
        | kinds_of(scripted_session(run))
        | set(LIFECYCLE_KINDS)
        | TURN_END_KINDS
        | LEGACY_SESSION_KINDS
    )


def header(source: str) -> list[str]:
    return [
        "// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0",
        "// Copyright (C) 2026 Peter Laffey",
        f"// GENERATED by scripts/generate/gen_kinds.py from {source}.",
        "// Do not edit. Regenerate: uv run --project . python scripts/generate/gen_kinds.py",
        "// tests/test_envelope_kinds_generated_096.py fails when this file is stale.",
        "",
    ]


def enum_object(name: str, members: type[Enum]) -> list[str]:
    return [
        f"export const {name} = {{",
        *[f"  {member.name}: {json.dumps(member.value)}," for member in members],
        "} as const;",
        "",
        f"export type {name}Value = typeof {name}[keyof typeof {name}];",
        "",
    ]


def short_name(kind: str) -> str:
    return kind.removeprefix("substrate.")


def render(kinds: set[str]) -> str:
    counted = Counter(short_name(kind) for kind in kinds)
    clash = sorted(name for name, count in counted.items() if count > 1)
    if clash:
        raise SystemExit(
            f"gen_kinds: kind names collide once the substrate. prefix is dropped: {clash}"
        )
    lines = [
        *header("the parts of the session's Topology"),
        "/* eslint-disable no-restricted-syntax -- this file defines the kind strings the rule bans; EnvelopeKind.* cannot name itself */",
        "export const EnvelopeKind = {",
        *[f'  {short_name(kind)}: "{kind}",' for kind in sorted(kinds, key=short_name)],
        "} as const;",
        "",
        "export type EnvelopeKindValue = typeof EnvelopeKind[keyof typeof EnvelopeKind];",
        "",
    ]
    return "\n".join(lines)


def render_statuses() -> str:
    lines = [
        *header("the kernel's status enums"),
        *enum_object("SessionStatus", SessionStatus),
        *enum_object("TaskStatus", TaskStatus),
    ]
    return "\n".join(lines)


def render_controls() -> str:
    lines = [
        *header("the kernel's session vocabulary (§ T)"),
        *enum_object("LengthPosition", LengthPosition),
        *enum_object("TonePosition", TonePosition),
        *enum_object("HandoffPosition", HandoffPosition),
        f"export const LENGTH_DEFAULT = LengthPosition.{LENGTH_DEFAULT.name};",
        f"export const TONE_DEFAULT = TonePosition.{TONE_DEFAULT.name};",
        f"export const HANDOFF_DEFAULT = HandoffPosition.{HANDOFF_DEFAULT.name};",
        "",
        "export const GUIDANCE_LEVEL_BUNDLES = {",
        *[f'  "{level.value}": "{bundle}",' for level, bundle in LEVEL_BUNDLES.items()],
        "} as const;",
        "",
        "export type GuidanceLevelValue = keyof typeof GUIDANCE_LEVEL_BUNDLES;",
        "",
    ]
    return "\n".join(lines)


def measure_line(measure: language_catalog.Measure) -> str:
    explanation = language_settings.full_explanation(measure.name, measure.explanation)
    fields = {
        "short": json.dumps(measure.short),
        "unit": json.dumps(measure.unit),
        "family": json.dumps(measure.family.value),
        "group": json.dumps(language_settings.group_of(measure.name).value),
        "low": f"{measure.low:g}",
        "high": f"{measure.high:g}",
        "explanation": json.dumps(explanation, ensure_ascii=False),
        "count": json.dumps(measure.count),
    }
    written = ", ".join(f"{field}: {value}" for field, value in fields.items())
    return f"  {json.dumps(measure.name)}: {{ {written} }},"


def intent_lines() -> list[str]:
    lines = []
    for control in dict.fromkeys(control for control, _position in LANGUAGE_INTENTS):
        lines.append(f"  {json.dumps(str(control))}: {{")
        for (owner, position), intents in LANGUAGE_INTENTS.items():
            if owner == control:
                pairs = [[measure, str(direction)] for measure, direction in intents]
                lines.append(f"    {json.dumps(str(position))}: {json.dumps(pairs)},")
        lines.append("  },")
    return lines


def render_language_measures() -> str:
    watched = json.dumps(list(language_settings.WATCHED))
    lanes = json.dumps(list(language_settings.RELATION_LANES))
    lines = [
        *header("the kernel's language catalog (K312)"),
        *enum_object("LanguageGroup", language_settings.Group),
        "export interface LanguageMeasure {",
        "  short: string; unit: string; family: string; group: LanguageGroupValue;",
        "  low: number; high: number; explanation: string; count: boolean;",
        "}",
        "",
        "export const LANGUAGE_MEASURES: Record<string, LanguageMeasure> = {",
        *[measure_line(measure) for measure in language_catalog.CATALOG.values()],
        "};",
        "",
        "// The measures the live drift detector watches, in its order.",
        f"export const LANGUAGE_WATCHED = {watched} as const;",
        f"export const LANGUAGE_WARMUP = {language_drift.DEFAULT_DRIFT.warmup};",
        "// The relation measures the turns stream shows, in order.",
        f"export const LANGUAGE_RELATION_LANES = {lanes} as const;",
        "// The words each side's window needs before style match is measured.",
        f"export const LANGUAGE_LSM_MIN_WORDS = {language_catalog.LSM_MIN_WORDS};",
        "",
        "// control -> position -> [measure, direction]: what each length and tone text states.",
        "export const LANGUAGE_INTENTS: Record<string, Record<string, [string, string][]>> = {",
        *intent_lines(),
        "};",
        "",
    ]
    return "\n".join(lines)


def outputs() -> dict[Path, str]:
    return {
        OUT: render(session_kinds()),
        STATUS_OUT: render_statuses(),
        CONTROLS_OUT: render_controls(),
        LANGUAGE_OUT: render_language_measures(),
    }


def report_stale(texts: dict[Path, str]) -> int:
    stale = [path for path, text in texts.items() if not path.exists() or path.read_text() != text]
    for path in stale:
        sys.stderr.write(f"gen_kinds: {path} is stale; regenerate it\n")
    return 1 if stale else 0


def main(arguments: list[str]) -> int:
    texts = outputs()
    if "--check" in arguments:
        return report_stale(texts)
    for path, text in texts.items():
        path.write_text(text)
        print(f"gen_kinds: wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
```

2. The format:

```
uv run --project . ruff format scripts/generate/gen_kinds.py
```

### Content assertions

- `sh -c '! grep -nE "[Ss]print|Hunt|Sep 23|noqa" scripts/generate/gen_kinds.py'`
- `sh -c '! grep -nE "^ +(from|import) " scripts/generate/gen_kinds.py'`
- The generator writes what is committed: `sh -c 'uv run --project . python scripts/generate/gen_kinds.py && git diff --exit-code -- src/renderer/vocabulary'`
- The old generator and the new one say the same when a file is stale and when one is missing. The files are put back:

```
bash -c '
set -eu
kept=$(mktemp -d)
git show HEAD:scripts/generate/gen_kinds.py > scripts/generate/before.py
trap "rm -f scripts/generate/before.py; git checkout HEAD -- src/renderer/vocabulary" EXIT
compare() {
  for name in before gen_kinds; do (set +e; uv run --project . python "scripts/generate/$name.py" --check; echo "exit $?") > "$kept/$name" 2>&1; done
  cmp "$kept/before" "$kept/gen_kinds"; grep -q "exit 1" "$kept/gen_kinds"
}
printf "x" >> src/renderer/vocabulary/controls.gen.ts; compare
rm src/renderer/vocabulary/statuses.gen.ts; compare
'
```

- Two kinds that differ in the prefix alone are refused, in the same words:

```
PYTHONPATH=scripts/generate uv run --project . python -c '
import gen_kinds
try:
    gen_kinds.render({"substrate.Same", "Same", "Other"})
except SystemExit as refused:
    assert str(refused) == "gen_kinds: kind names collide once the substrate. prefix is dropped: [\x27Same\x27]", refused
else:
    raise AssertionError("not refused")
'
```

### Command exit codes

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 scripts/generate/gen_kinds.py` returns 0
- `uv run --project . ruff check scripts/generate` returns 0
- `uv run --project . ruff format --check scripts/generate` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/generate/gen_kinds.py` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/generate/gen_kinds.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_envelope_kinds_generated_096.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The third assertion writes the files and finds no difference.

## rules

- 9: every import stands at the top. The root of the repository goes on the path first; ruff's `E402` allows a change of `sys.path` between imports, so no line needs an ignore.
- 12: an enum's object was written out three times and the head of a file four. Existing parts used: `Counter`, `json.dumps`.
- 14: each file has its function, and each repeated part of a file has its own.

## done criteria

The generated files are unchanged, and no import stands inside a function.

## notes

The words "(K312)" and "(§ T)" stand in the generated files. They stay, because the files do not change by a byte.

`Measure` is a name of the catalog's face. If a card of `session-records-and-language` has moved one of the imported names, the script fails as it loads, and the builder stops.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
