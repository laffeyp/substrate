# ROADMAP — refactor safety net (sequence stage 1)

*2026-11-23. The first epic of the substrate refactor, planned per `../substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-refactor-breakdown-workflow.md`. It runs stage 1 of `../substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md`, serving the design in `../substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md`. This is the roadmap, the first of the epic's four planning documents; requirements, breakdown and cards follow it.*

## Why this epic

Every later stage of the refactor claims to preserve behaviour. Today only the full suite checks that, and it regenerates each run's record, so it cannot catch a renaming conversion before the record itself changes. This epic builds the net: a comparator that grades a converted run against a committed record through an old-to-new name map, characterization tests for the behaviour the committed records never exercise, and a parked-session fixture that proves a session resumes across an upgrade. It changes no product behaviour; it adds the checks the conversions close against.

## What it delivers

- A Golden Master comparator. It compares a run against a committed record by equivalence through `inspect.first_divergence` — ULIDs and `t` differ every run — and it takes a committed old-to-new name map, compares every frame after the mapping, and reports all differences, so a renaming conversion is checkable before its record regenerates.
- Characterization tests for the session paths the committed records do not reach: resume, interrupt, a change of settings, an MCP call, language measurement; and for the kernel failure paths that write frames directly.
- A session record parked by today's code, committed once as a fixture and resumed as a test.
- Shared test helpers moved to `tests/support/`.
- substrate-ui's build-table commands 1 to 7 recorded as the starting state. No substrate-ui code changes.

## Outside this epic

No conversion, no new type, no kernel change, no rename. The comparator's name map carries no real entries until the first conversion (stage 5) fills it. Nothing in substrate-ui changes beyond recording its current gate state.

## Preconditions

None. The sequence and the breakdown both name this epic as dependent on nothing, so it runs now. It must land before the first conversion (stage 5), which is the first stage to claim behaviour preserved.

## Technical decisions

- Equivalence, not byte-identity. The comparator folds the record's run-varying identity — `run_id`, per-Producer instance/parent ULIDs, `t` — out before comparing, the set `inspect.first_divergence` already normalizes for D-8. The requirements step pins that exact set from `inspect.py` so a clean run never false-diverges.
- The name map is the seam. A committed old-to-new name map lets a renaming conversion be graded before its record is regenerated under the new names; the later conversions write their renames into that map.
- Characterization over the gaps. The committed records miss the error and resume paths by construction; the characterization tests cover exactly those, as confirmed-good captures (TECHNIQUES #38).
- One test home. The shared helpers move to `tests/support/` once, a Wave-0 carry the rest of the epic imports.

## Order of work

Readers before writers; the carry first.

1. Shared test helpers to `tests/support/` — the carry the later cards import.
2. The comparator and its name map, with the test that alters one payload field in one committed record and asserts the comparator reports it.
3. Characterization tests for the session paths the records miss — resume, interrupt, settings change, MCP call, language measurement — one card per path or a short chain where a path needs more than two files.
4. Characterization tests for the kernel failure paths that write frames directly.
5. The parked-session fixture and its resume test.
6. An integration card running the epic's full observation contract.

Each card is at most two files and one concept; a path that needs more becomes a chain of three to five. Cards continue substrate's sprint series from 358 (the last is 357).

## Verification — the epic's observation contract

The real path, not a stand-in (hard rule 9, and the breakdown's own code-editor lesson). A card closes when its characterization test passes on today's code and, for the comparator card, a planted single-field change is reported. The epic closes when `scripts/ci_local.sh` is green, the 17 conformance checks pass, and the parked-session fixture resumes.

## Close discipline

The 2026-11-20 review found the breakdown drops four kit disciplines; this epic's cards carry them.

- The Rubber Duck Pass at every card close: narrate the run's event stream in the vocabulary's own terms. The record is a real external check surface, and narrating the comparator's diff in the vocabulary is the pass with teeth.
- A COMPREHENSION_AFFIRMATION at the epic's first session, and again after a gap over two weeks or a vocabulary bump. This epic bumps no vocabulary.
- Each per-site decision the paper leaves open is an `agent-resolved` entry on `process/BLACKBOARD.md`, with its grounds — not a chat aside.
- The signal contract of each card is the record's own events and the comparator output; no new tag is proposed.

No deletion arises here: the epic only adds.

## Risks

- The comparator's identity-folding set must equal `inspect`'s D-8 normalization exactly, or a clean rerun false-diverges. The requirements step pins the set from `inspect.py` before the comparator card.
- The parked-session fixture must be a record parked by today's code. A record regenerated under later code would not prove resume-across-upgrade; it is committed once and never regenerated.
