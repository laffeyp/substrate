# REVIEW-2026-11-28-delegation — the delegation system against its original goals

*2026-11-28. Reviewer role: no code is edited here. The trigger: on 2026-11-28 a working session ran a real multi-phase delegated task — a document review fanned out to child sessions on another driver — and hit three defects in five `delegate` calls. Every code claim cites file:line at kernel HEAD `4b126df3`, re-verified unchanged at `70f41b33` (sprint 429, the registry split, landed during the writing; it does not touch `delegate.py`). Every live-use claim cites the session record it happened in; those records are on disk under `~/.substrate-next/sessions/<id>/record`.*

---

## 1. The original goals

Four statements define what delegation is for.

**G1 — the open-ended child (research r8 § 4.6, 2026-10-13, `2026-10-13-core-topologies/superseded/RESEARCH-2026-10-13-core-topologies-r8.md:168-170`):** "Delegate stays the open-ended shape: a child session given a task in prose, interactive. It becomes one kind of child, a session, so that every child has a pane a person can write to; the child's model defaults to the caller's, never the stand-in; the bare `tool_loop` child and its 6-step cap go. Its answer folds back as today."

**G2 — every child a registry session (roadmap r3 card K333, `2026-10-13-core-topologies/ROADMAP-2026-10-14-core-topologies-r3.md`; sprint 333, closed 2026-10-14):** "every child a registry session on the caller's model unless named, in the caller's workspace, with its bundle, length, tone and tools, `composite_of` the caller; the bare `tool_loop` child, its runner, `child_max_steps` and the per-call `baseline` gone" (`process/sprints/sprint-333-delegate-session-child.md`).

**G3 — the standing session as a producer (research r10 § 2, 2026-10-25, `2026-10-13-core-topologies/superseded/RESEARCH-2026-10-25-core-topologies-r10.md:37` — the last authoritative design; rounds 11–17 are void per `process/BLACKBOARD.md` 2026-10-27):** "A role that keeps its context across turns, such as the standing reviewer, is a registry session addressed by name. `delegate`'s `child_session_name` path already runs one turn on such a session through `SessionRegistry.turn_sync` and returns its reply." The autonomous build's standing reviewer (the 2026-09-24 note, point 3: "a standing reviewer topology... opened up and instantiated at the same time as the autonomous build topology") and debate's speakers (r10 § 4.7) are both designed on this mechanism.

**G4 — the next phase (the Architect, chat, 2026-11-28):** the next Substrate UI carries all the delegatable topologies. The delegation system is the substrate they compose on.

A historical note: the registry itself moved from substrate-ui into substrate so `delegate` could type it — before the move, the `child_session_name` path "used `Any` + `type(exc).__name__ == "SessionEndedMidTurn"` duck-typing hacks to avoid the import" (`process/BLACKBOARD.md` line 745). Name-routed standing sessions were load-bearing enough to move a subsystem for.

## 2. The system as built

`src/substrate/topologies/tool_loop/delegate.py`, three paths:

- **Single child** (`:267-291`): opens a registry session with `name=None` hardcoded (`:276`), driver = the call's `model` else the caller's (`:271`), the caller's workspace, bundle, tools, length, tone and handoff inherited (`:272-278`, `:144-147`). The answer is the child's last final reply (`:186`).
- **Standing session** (`_to_standing`, `:293-346`): resolves the argument through `session_registry.by_name(name)` (`:294`) and raises `ValueError("delegate: unknown session name: ...")` on a miss (`:296`). It resolves names only — a session id is not accepted. It runs one turn under the session's turn lock and returns the first final reply past the tail seq (`:331-340`).
- **Fan-out** (`_fanout`, `:348-401`): one `ThreadPoolExecutor` worker per spec (`:384`); each child's registry name comes from `spec["session_name"]` (`:379`); the answer map is keyed by `spec["name"]`, defaulting to `c0, c1, ...` (`:357`, `:363`, `:386`).

The schema (`:415-492`) declares for fan-out items a property named `name` — "optional stable name for this child" (`:480-484`) — and no property named `session_name`.

Caps: depth 5, 16 children per tool instance, 64 per tree (`:197-200`); a context slice caps at 8,192 bytes (`:45`).

The fold-back cap lives one layer up: `_MAX_RESULT_BYTES = 12_000` (`tool_loop/__init__.py:58`). A tool result whose canonical bytes exceed it is replaced wholesale with `"[<tool> output was <n> bytes — too large to inline; narrow the request]"` (`:484`). `read_file` alone gets a continuation marker (`:453-482`); every other tool's result is destroyed and replaced by the notice.

## 3. The live exercise, 2026-11-28

Session `s_1a864cef8b484348873683b0` (driver kimi-k3:cloud) delegated a document review to children on glm-5.3:cloud. Five calls, in order:

1. `delegate(task=..., model="glm-5.3:cloud")` — single child. Returned the answer and `session_id s_17fc9df058254acca1ab9e73`. The child parked with `name: None`.
2. `delegate(task=..., child_session_name="s_17fc9df058254acca1ab9e73")` — an attempt to continue the child's work. `ValueError: delegate: unknown session name: 's_17fc9df058254acca1ab9e73'`. The id is not a name.
3. `delegate(children=[{name: "vision-review", task=...}])` — fan-out, naming the child per the schema. Returned the answer under the key `vision-review`, `session_id s_2cfeb300f98d4fc4b0fae4df`. The registry name stayed `None`: the code read `session_name`, the schema declared `name`.
4. `delegate(child_session_name="vision-review")` and `delegate(child_session_name="s_2cfeb300f98d4fc4b0fae4df")` — both `ValueError: unknown session name`. The named-at-fan-out child is as unreachable as the unnamed one.
5. Two more fan-out children did the work in fresh sessions: `vision-review-b` (`s_d8ae963b36784c569b3c86f3`, claim extraction) and `vision-review-c` (`s_3f4230d7d14644aaa45067cf`, the verification pass). What one standing reviewer should have done across three turns, three fresh sessions did — each re-reading the same inputs from scratch.

Then the fold-back failed. `vision-review-c`'s answer was 13,017 characters; the result dict's canonical form was 13,579 bytes. The caller received: `[delegate output was 13579 bytes — too large to inline; narrow the request]`. The notice replaced the whole dict — `session_id` and `child_root` went with it. `delegate` has no parameter that narrows an answer; the instruction is dead. The answer was recovered out-of-band: `list_sessions` showed the parked children (all `name: None`), and a scan of `s_3f4230d7d14644aaa45067cf/record/events-000001.open.jsonl` for the last `ModelReply` text read the answer from the record directly. `inspect_record` results truncated the same way twice during the recovery (13,759 and 14,074 bytes).

Four children from one afternoon's work, all parked, all nameless, all unreachable by the tool that made them.

## 4. Findings

**F1 — No delegate-created session is addressable. Defect; breaks G3.** The single-child path hardcodes `name=None` (`delegate.py:276`). The fan-out path reads `spec["session_name"]` while the schema declares `name` (`:379` vs `:480`) — a silent no-op: no error, the name just vanishes into the answer map's key. `_to_standing` resolves names only, not ids (`:294-296`). Net: `child_session_name` reaches only sessions a person named out-of-band (the CLI's `session_set_name`, `cli.py:1603`; the app's session naming, substrate-ui U145). The model that created a child can never route to it.

**F2 — The fold-back destroys exactly the answers with the most work in them. Defect; breaks G1's "its answer folds back."** Over 12,000 bytes the result is replaced by a notice that drops the recovery handles (`session_id`, `child_root`) and advises narrowing a call that has no narrowing parameter (`tool_loop/__init__.py:58,484`). `read_file` has a continuation; `delegate`, `build`, `review` and `inspect_record` do not. The answer survives — the child's record holds it — but the tool gives no pointer to it. This session lost one delegate answer and two `inspect_record` results to the cap.

**F3 — Naming is a human-only surface. Design gap; breaks G3.** No tool in the suite names a session, at creation or after. The schema's "optional stable name for this child" (`:482-483`) names the answer-map key, not the session. The standing reviewer the autonomous build composes (G3) is a session the topology opens and addresses by name; today a model cannot set one up without a person naming sessions by hand.

**F4 — Parked children accumulate with no tool-surface lifecycle.** Each `delegate` call leaves a parked session. The `run` tool controls runs, not sessions; the cascade end fires only with the caller's own end (`delegate.py:6-8`), and the caller is the long-lived working session. Four parked children from one afternoon's review.

**F5 — What held.** The failures arrived as typed `ValueError`s the model read, not crashes. Fan-out ran children in parallel with failures isolated per child (`:386-400`). A kimi parent drove glm children; bundle, tools and workspace inherited as designed. The record was the recovery substrate for F2 — the source of truth held when the tool surface failed. The three-phase review completed despite F1–F3. The pattern is right; the addressing and the fold-back are broken.

## 5. Goal by goal

| Goal | Status | Evidence |
|---|---|---|
| G1: every child a session, with a pane a person can write to | met | sprint 333; children are registry sessions; substrate-ui U183 opened interactive panes |
| G1: the child's model defaults to the caller's, never the stand-in | met | `delegate.py:271` |
| G1: the bare `tool_loop` child and its 6-step cap go | met | sprint 333 result |
| G1: its answer folds back | **partial** | folds back only under 12,000 bytes (F2) |
| G2: caller as parent, cascaded end | met | `composite_of` (`:143`); `descendants` for the cascade |
| G3: standing sessions addressed by name, as the standing-role mechanism | **broken for delegate-created sessions** | F1, F3; works only for sessions named out-of-band (`test_delegate_via_standing_session.py` names its reviewer at `registry.create`) |
| G4: the delegatable topologies compose on this | **at risk** | r10's shapes instantiate standing sessions (the autonomous build's reviewer, debate's speakers) and session children (swarm's card producers, best-of-N drafters) programmatically; F1/F3 block the standing half, F2 caps every report fold-back |

## 6. Why the tests did not catch it

Seven delegate test files, 1,442 lines, all green. `test_delegate_via_standing_session.py` creates its standing session with `name="reviewer"` at `registry.create` — name-routing is exercised only with an out-of-band name, never with a name the delegate call itself supplied. No test creates a child via `delegate` and then routes a second call to it. No test's answer exceeds 12,000 bytes. `test_delegate_schema_six_fields.py` locks the schema's `name` property into the wire shape, and nothing tests that `_fanout` reads it — the code reads `session_name`. A green suite over live defects: the same shape as the kernel's own 2026-11-28 FAILURE entry on stage 7 — graded on non-regression while the goal sat unmet.

## 7. What the next phase runs on

The delegatable topologies (r10 §§ 4.2–4.7) are the next phase (G4). Their mechanisms are the two this review found broken or capped: standing sessions addressed by name, and reports folding back to the caller. Fix directions, stated as the review's conclusions — the design is a roadmap's job, not this document's:

1. Honor a name on every creation path: the single-child call takes an optional name; `_fanout` reads the schema's `name` key; the name lands in the registry, not only in the answer map.
2. Let `_to_standing` resolve a session id as well as a name, or give the call a separate `child_session_id` field.
3. Give the fold-back a continuation or a pointer: the answer is already on the child's record; an over-cap notice that carries `child_root` turns F2 from a loss into a redirect. The blob store is the existing mechanism for oversized payloads.
4. A tool-surface lifecycle for parked children: list, address, end.

Scope note: `build`, `review` and `run` share the session-child machinery and the 12,000-byte fold-back cap. This review exercised `delegate` live; the F2 finding extends to them by code read, not by live exercise.

## 8. Sources

Documents: `2026-10-13-core-topologies/superseded/RESEARCH-2026-10-13-core-topologies-r8.md` § 4.6; `2026-10-13-core-topologies/superseded/RESEARCH-2026-10-25-core-topologies-r10.md` § 2, §§ 4.2–4.7; `2026-10-13-core-topologies/ROADMAP-2026-10-14-core-topologies-r3.md`; `process/sprints/sprint-333-delegate-session-child.md`; `substrate-ui/process/methodology/2026-09-24-autonomous-build-topology.md`; `process/BLACKBOARD.md` line 745 (the F-API-6 registry move) and the 2026-10-27 void entry (rounds 11–17).

Code at HEAD `4b126df3`: `src/substrate/topologies/tool_loop/delegate.py` (whole file); `src/substrate/topologies/tool_loop/__init__.py:58,453-484`; `src/substrate/cli.py:1603`; `src/substrate/topologies/session_registry.py` (`by_name` at :535 and :1487).

Tests: `tests/test_delegate_session_child_333.py`, `test_delegate_via_standing_session.py`, `test_delegate_per_call_child_session_name.py`, `test_delegate_per_call_context.py`, `test_delegate_reaches_an_ended_or_vanished_session.py`, `test_delegate_schema_six_fields.py`, `test_realmodel_delegate_standing.py` — 1,442 lines.

Live records, 2026-11-28, under `~/.substrate-next/sessions/`: `s_1a864cef8b484348873683b0` (the caller), `s_17fc9df058254acca1ab9e73`, `s_2cfeb300f98d4fc4b0fae4df`, `s_d8ae963b36784c569b3c86f3`, `s_3f4230d7d14644aaa45067cf` (the four children).
