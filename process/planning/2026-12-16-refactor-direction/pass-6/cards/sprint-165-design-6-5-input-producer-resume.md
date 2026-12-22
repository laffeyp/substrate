---
id: 165
status: pending
phase: 6
pass_kind: docs
---

# Sprint 165 — design §6.5 outside input through input_producer

## scope

In `docs/specs/design_spec/draft2.md`, replace **§6.5 Halt-with-resume UX** (lines 1085–1127) so resume and at-rest input go through `input_producer`, `Initial`, `Topology.resume`, and `append_input` — not raw file injection or "external injection" without a Producer — matching `docs/api.md`, `src/substrate/topology/at_rest.py`, and `src/substrate_command_line/resume.py`.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/api.md`, sections `Topology`, `Runtime`, `append_input`, `input_producer`
- `src/substrate/producer/input_producer.py`
- `src/substrate/topology/at_rest.py`
- `src/substrate/topology/topology.py`, `resume`
- `src/substrate_command_line/resume.py`
- `docs/specs/design_spec/draft2.md`

## signal contract

### Emits

None — documentation. Signal contract: none — behavior-preserving.

### Consumes

- the files under `context_files`

### Invariants

- The resumable-terminal constraint paragraph (old lines 1116–1127) is kept with at most wording tweaks for `input_producer`; substance unchanged.

## artifact contract

### Files created

- none

### Files modified

- `docs/specs/design_spec/draft2.md`

### Steps

Replace lines 1085–1127 (from `### 6.5 Halt-with-resume UX` through the paragraph ending "documents why.") with the block below. The inner CLI sample is a four-backtick fence so it does not close this card fence:

````markdown
### 6.5 Halt-with-resume UX

A run that pauses on `pause-await-input`:

```
$ rostrum run --topology with_human_review
Run paused awaiting input.
record_root: ./runs/01JFAB...
pause_condition: architect provides a DecisionMade event (topology-defined)
exit code: 2
```

The exit code 2 indicates pause (not failure). To continue:

- **Live writer.** `await topology.resume(record_root, Initial(input_producer(...), input))`
  on the same topology the paused run used, with the first run started
  `persistent=True`.
- **Record at rest.** `append_input(record_root, Initial(input_producer(...), input))`
  when no `Runtime` holds the record — the same frames a live run
  writes: `TriggerFired`, `ProducerStarted`, the application event,
  `ProducerCompleted`, then pause restated or the next run's
  `RunStarted` per `docs/api.md`.

The CLI may expose this as `rostrum resume <root> --topology-module … --input path:factory`,
where `factory()` returns an `Initial`; that is not a raw JSON line on
the lifecycle path.

The outside event is declared through `input_producer` and validated
like any Producer emission (payload Struct types in `emits`);
reserved `substrate.*` kinds are refused. It is not a special
"external injection" with only canonical whitelist and no
`producer_kind`.

**Resumable-terminal constraint.** A pausable topology MUST finalise on a
**process-local** condition — quiescence (`quiescence_with_watchdog`) or a
count threshold (`threshold_count`) — and MUST NOT use `all_completed`.
`all_completed` compares started-vs-ended counts, but a pause trips while
the emitting Producer is still inflight, so its `ProducerStarted` has no
durable end across the pause: on resume the restored `started > ended` and
`completed >= started` can never be met, and the run would never finalise.
The runtime guards this — a resumed run that goes fully quiescent while its
policy still returns CONTINUE is recorded as a `RunFinalised` with reason
`"stuck_quiescent"` and FAILS loudly rather than hanging — but the correct
fix is to choose a process-local terminal. (The reference R-2 pipeline does
this and documents why.)
````

The inner ` ``` ` fence is the CLI sample. The outer ` ```` ` fence is this card. Copy into the spec so the sample stays a closed code fence and the Live writer / Record at rest / resumable-terminal paragraphs remain.

### Content assertions

- `sh -c "grep -A80 '### 6.5 Halt-with-resume' docs/specs/design_spec/draft2.md | grep -q append_input"` returns 0.
- `sh -c "grep -A80 '### 6.5 Halt-with-resume' docs/specs/design_spec/draft2.md | grep -q input_producer"` returns 0.
- `sh -c "grep -A80 '### 6.5 Halt-with-resume' docs/specs/design_spec/draft2.md | grep -q Topology.resume"` returns 0.
- `sh -c "! grep -n 'decision.json' docs/specs/design_spec/draft2.md"` returns 0 (C11a: must fail on `28293b02` while lines 1093 and 1102 still cite that path).
- `sh -c "! grep -n '/tmp/decision' docs/specs/design_spec/draft2.md"` returns 0.

Do not grep the words `external injection`: the new paragraph still uses that phrase to name the form it is not.

### Command exit codes

No Python files change: no ruff or pytest.

## observation contract

None — documentation only.

## done criteria

§6.5 describes `input_producer` / `Initial` / `Topology.resume` / `append_input`; external-injection and bare JSON resume examples are gone.

## notes

- Placeholder CLI name `rostrum` stays per design spec §3.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract: none — behavior-preserving.
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; observation contract stated none.
- [x] Sprint sweet spot: one file, one concept.