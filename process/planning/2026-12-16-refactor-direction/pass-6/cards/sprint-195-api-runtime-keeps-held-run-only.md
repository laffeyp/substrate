---
id: 195
status: pending
phase: 6
pass_kind: docs
---

# Sprint 195 — the api page keeps Runtime for a held run

## scope

`docs/api.md` under `Runtime` drops the deprecated ways to run a topology or resume with `resume_event` or `inject_event`, and keeps the sentence that code constructs a `Runtime` to reach a run while it goes on (`T0.md`).

## prerequisites

- 194

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/api.md`, as card 194 leaves it
- `process/planning/2026-12-16-refactor-direction/pass-6/T0.md`
- `src/substrate/topology/runtime.py`, public methods as card 040 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `Runtime.run` remains documented as the method on an instance substrate-ui still calls; it is not described as the way to run a topology from cold start.

## artifact contract

### Files created

- none

### Files modified

- `docs/api.md`

### Edits

**`### \`Runtime\``**, after the paragraph that ends with `` `loop` is the event loop ``.

Delete the single paragraph that begins `Deprecated: \`await runtime.run(topology`.

Replace it with:

```markdown
`await runtime.run(topology, name=None)` on a `Runtime` the caller already holds starts that topology on the record root the instance was made for. `Topology.run` is the usual way to run a topology from outside: it makes a `Runtime`, calls `.run`, and returns the `RunResult`. Code that must keep the instance, such as the session dispatcher, constructs a `Runtime` and passes it `topology` on `.run` from its thread. `await runtime.resume_with(topology, initial)` continues a paused run by starting an input Producer; `Topology.resume` is the entry that takes a record folder and an `Initial`.
```

### Content assertions

```
git grep -n 'await runtime.run(topology, name=None)' docs/api.md
```

returns exit 0.

```
git grep -n 'Code that must keep the instance' docs/api.md
```

returns exit 0.

`inject_event` / `resume_event` on the remaining `ExternalEvent` paragraph are card 196.

### Command exit codes

- none (Markdown only)

## done criteria

Runtime documentation matches parallel change: topology entry vs held instance.

## notes

Uses existing parts: `Topology.run`, `Topology.resume`, `Runtime.resume_with`, `Initial` (`rule 12`).

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; design canon included if UI-touching; SDK bridge mappings referenced if LLM-integration.
- [x] Signal contract's `Emits` list references only tags in `signals/0.1.json`.
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] If `pass_kind: functional` or `observation`: observation contract is present.
- [x] Sprint sweet spot honored: ≤2 files modified, one concept. (If not, split into a chain.)