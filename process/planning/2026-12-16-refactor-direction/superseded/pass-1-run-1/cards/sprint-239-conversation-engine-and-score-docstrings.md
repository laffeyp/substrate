# Sprint 239 — the conversation engine and the score command each open with one plain sentence

```yaml
---
id: 239
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Replace the module docstring of `src/substrate/examples/conversation/engine.py` (29 lines citing "Wave 13", "Stage 5 of the substrate refactor", "design review r3" and the path `web/app/derive/structure.ts`, which exists in neither repository) and that of `src/substrate/examples/conversation/score.py` (which names the module path `examples.conversation.score`, which does not exist) with one plain sentence each. The property to check: each module docstring is one line, equal to the sentence below, and the conversation tests pass.

## prerequisites

- none. Deck order: after 238.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/conversation/engine.py` (235 lines)
- `src/substrate/examples/conversation/score.py` (53 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2 of each file, the licence header, are not changed. Neither file has a NOTE comment.
- Only the module docstrings change. The docstring of the `score` function (`score.py:26-28`) is the command's `--help` text and stays (`process/WORKING_AGREEMENT.md:11`).
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/conversation/engine.py`
- `src/substrate/examples/conversation/score.py`

### Steps

1. In `engine.py`, replace lines 3–31.

   Old:

```python
"""Conversation topology — the general N-speaker turn-based substrate (Wave 13).

The shape every conversation demo lifted from the recursive_strategy_refinment precursor
(debate, prisoner's dilemma, intel asymmetry, natural conversation) instantiates: N speaker
Producers take turns; each reads the transcript-so-far and emits one Turn; a round-robin
Trigger fires the next speaker; the run is bounded by a round budget and ended early when any
speaker emits Converged. The precursor hand-rolled this as a cascade scheduler; here it falls
out of Producers + one Trigger per speaker + a transcript View + a threshold termination.

Demos are thin configs over this: debate = two opposing-stipulated responders; prisoner's
dilemma = two responders with asymmetric payoff prompts; intel asymmetry = two responders with
private-knowledge inputs. The system prompts live with each demo; this module is the substrate.

Determinism note: this is TURN-BASED (speaker k+1 fires when speaker k's Turn lands), the
deterministic core. The precursor's concurrent chunked-cascade (all N stream at once, next
fires at a chunk boundary) is the pair_coding pattern; a conversation can adopt it later, but
turn-based keeps the CI record deterministic for Level-2 replay.

Stage 5 of the substrate refactor: `conversation_topology` returns a frozen typed `Topology`
declaration (design review r3 "Topology construction"), not a builder-function callback.
Names derive from the code or pin to the closed `_Vocab` / instrument-name enums where the name is
a contract on the record: speaker kinds derive as `speaker-<i>` (body `speaker` + per-copy key); the
transcript View pins to `transcript` (every speaker and instrument reads it); the round-robin
Triggers derive as `<next-speaker>-on-turn`; the `cg` / `repair` Route slots pin to the names the
speaker reads from `staged`. An instrument is a `Fragment` (one Producer, one `PerEvent` Trigger
pinned to the Producer's kind so `t.id == t.starts` holds for `web/app/derive/structure.ts`, and an
optional Route). The events are byte-identical to the pre-conversion builder's under a committed
derived-name map (only the derived names and `fingerprint.qualname` differ).
"""
```

   New:

```python
"""Builds the turn-based conversation Topology that the four conversation examples configure."""
```

   The file becomes 207 lines; line 4 is blank and line 5 is `from __future__ import annotations`.

2. In `score.py`, replace line 3.

   Old:

```python
"""Score a record's Grade events: `python -m examples.conversation.score ROOT`."""
```

   New:

```python
"""Command that scores a record's Grade events under a proper scoring rule, per speaker."""
```

   The file stays 53 lines.

### Content assertions

- `sed -n 3p src/substrate/examples/conversation/engine.py` prints `"""Builds the turn-based conversation Topology that the four conversation examples configure."""`.
- `sed -n 5p src/substrate/examples/conversation/engine.py` prints `from __future__ import annotations`.
- `test "$(wc -l < src/substrate/examples/conversation/engine.py | tr -d ' ')" = 207` returns 0.
- `sed -n 3p src/substrate/examples/conversation/score.py` prints `"""Command that scores a record's Grade events under a proper scoring rule, per speaker."""`.
- `test "$(wc -l < src/substrate/examples/conversation/score.py | tr -d ' ')" = 53` returns 0.
- `sh -c "! grep -qiE 'wave 1|stage 5|review r3|structure\.ts|examples\.conversation\.score' src/substrate/examples/conversation/engine.py src/substrate/examples/conversation/score.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/conversation/engine.py src/substrate/examples/conversation/score.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/conversation/engine.py src/substrate/examples/conversation/score.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/conversation/engine.py src/substrate/examples/conversation/score.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/conversation -q -m "not realmodel"`

## observation contract

- The pytest command reports `31 passed`, as at `fbddbee4`.
- No record changes by design: a module docstring is in no record. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the licence header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Plan, pass 1, "Docstrings": each file opens with one plain sentence (PEP 257). Deck-chunk-1 Settled 9: the sentence says what the file does when pass 1 ends; the old paragraphs go.
- The module path in `score.py`'s old docstring is wrong: the module runs as `python -m substrate.examples.conversation.score` (`tests/examples/conversation/test_score_command.py:56`). The same wrong path stands in files outside this deck's set; this deck's "Outside this deck's files" lists them.
- `ls ../substrate-ui/web/app/derive/structure.ts` fails at substrate-ui `ca6087b5`, and substrate has no `web/` folder.
- `W505` holds docstrings to 100 columns; the new lines are 96 and 91.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
