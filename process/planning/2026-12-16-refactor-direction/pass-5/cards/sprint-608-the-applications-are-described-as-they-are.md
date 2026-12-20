---
id: 608
status: pending
phase: 5
pass_kind: docs
---

# Sprint 608 — the applications are described as they are

*Committed in substrate-ui.*

## scope

`backend/applications/README.md` describes the five applications, how each is started and what it records. The five manifests open with one description each and tell no history. The empty `per-turn.md` of the bundle `pair_coding` goes.

## prerequisites

- 602 (the path), 605 (the fields a manifest is read into)
- 411 (names the example topologies in the README)

## context_files

- `../standards/python-form.md`, rule 8
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "What goes"
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"
- `backend/applications/README.md`, the five `backend/applications/manifests/*.manifest.toml`
- `backend/applications/builders.py`, `pair_coding.py`, `one_shot_runs.py`
- `topologies/session/prompt_assembly/guidance_bundles/bundles.py`, `_read_prose_slot`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every key, value and default of every manifest stays. Only comments change.
- The bundle `pair_coding` loads with the same text: a missing slot file reads as an empty one.

## artifact contract

### Files created

- none

### Files modified

- `backend/applications/README.md`
- `backend/applications/manifests/best_of_n_verified.manifest.toml`, `code_review.manifest.toml`, `daily.manifest.toml`, `pair_coding.manifest.toml`, `research_sweep.manifest.toml`
- `backend/applications/manifests/pair_coding.bundle/per-turn.md`, removed

### Edits

1. What the manifests hold before the edit, kept for the comparison below:

```
uv run --project . python -c '
import json, tomllib
from pathlib import Path
print(json.dumps({path.name: tomllib.loads(path.read_text()) for path in sorted(Path("backend/applications/manifests").glob("*.toml"))}))
' > "$TMPDIR/manifests-before.json"
```

2. **`backend/applications/README.md`**, the whole file:

````markdown
# The applications

An application is a topology, or a pair of sessions, that is started from named inputs. A session's agent starts one with the tool `run_topology`, and a program with `POST /api/topology/<name>/run`. Each is declared in `manifests/<name>.manifest.toml`: its name, its inputs with their defaults, and the kind of its output. Every run writes a record, with one `ModelUsage` for each call of a model.

| Application | What it runs | Its inputs |
| --- | --- | --- |
| `code_review` | `FanoutReview` of substrate | `repo`, `ref`, `quorum`, a model for each of the five roles, `judge_model` |
| `best_of_n_verified` | `BestOfNVerified` of substrate | `task`, `n`, `max_rounds`, `drafter_model`, `verify_model` |
| `research_sweep` | `ResearchSweep` of substrate | `question`, `documents`, `reader_model`, `critic_model`, `synthesizer_model` |
| `pair_coding` | two sessions of the app | `workspace`, `builder_driver_model`, `reviewer_driver_model` |
| `daily` | a session of the app, opened with `POST /api/session` | `driver_model` |

The first three are example topologies. Substrate owns them, with their records and tests, in `example_topologies/`, and this folder holds no version of them. `builders.py` makes each from the inputs of a run.

## code_review

Reviewers in five roles, security, performance, style, correctness and clarity, read what a repository changed since `ref`, side by side. At `quorum` critiques a judge reads them and gives the verdict, and the reviewers still at work are stopped. The changes are those of tracked files and the untracked files that are new. A quorum above the number of roles counts as that number.

The record holds a `ReviewSubject`, a `CritiquePosted` for each reviewer, and one `VerdictRendered`.

```
uv run --project . python scripts/run_fanout_review.py --repo <path> --ref HEAD~1 --quorum 3
```

## best_of_n_verified

A model drafts `n` answers to a task, and each is verified. The first that passes is the answer. When none does, the reasons go into another round, up to `max_rounds`. Here the verifier is a model; it should be of another family than the drafter. Its reply is read for the first PASS or FAIL, and a reply with neither fails the draft.

The record holds a `Candidate` and a verdict for each draft, and then `Solved` or `Exhausted`.

```
uv run --project . python scripts/run_best_of_n_verified.py --task "..." --verifier-model claude --n 3
```

## research_sweep

A reader takes each document and writes down what bears on the question. A critic names what the findings leave open. A synthesizer writes the answer from both. A model that fails is recorded, and the sweep goes on without it.

`documents` is a list of objects with a `label` and a `text`. The record holds a `ReadRequest` and a `Finding` for each document, then `Gaps`, then `Synthesis`.

```
uv run --project . python scripts/run_research_sweep.py --dir docs --glob '*.md' --question "..."
```

## pair_coding

It opens two sessions on one workspace: a builder, and a reviewer that can read and not write. The builder is told to hand each change to the reviewer with the tool `delegate`. Ending or removing the builder ends the reviewer; ending the reviewer leaves the builder.

## Bundles

Four of the applications have a bundle of guidance, `manifests/<name>.bundle/`, which a session can open with by name.

## Tests

`tests/orchestration/applications/` builds each of the three topologies from the inputs of a run and runs it to its end, checks that every input a manifest names is one the topology takes, and reads how a run reports its end. The three scripts run the topologies with a real model.
````

3. **`best_of_n_verified.manifest.toml`**. Old, its first four lines:

```toml
# Application manifest — best_of_n_verified.
# Wraps best_of_n_verified_topology (best_of_n_verified.py:116). Generates
# N candidate answers, verifies each, retries up to `max_rounds` if all
# fail. Composes the `best_of_n_correction` primitive per §7.2.
```

New:

```toml
# The application best_of_n_verified: N answers to a task, each verified by a model, and another
# round, up to `max_rounds`, when none passes.
```

Below `max_rounds` the four comment lines go:

```toml
# Two roles-to-models bindings per §7.6 line 1038. `verify_model` may
# alternatively point at a deterministic Check function name (the
# topology's `verify: Check | Responder` union); the wire input is
# always a string — the daemon's resolver decides which shape to build.
```

4. **`code_review.manifest.toml`**. Old, its first four lines:

```toml
# Application manifest — code_review.
# Wraps fanout_review_topology (fanout_review.py:91). fanout_review is the
# outer wrapper over code_review_topology that adds `changed_files(repo, ref)`
# and emits a ReviewSubject event before the review fires (per §7.1).
```

New:

```toml
# The application code_review: what a repository changed since `ref`, read by five reviewers, each
# with a role and a model of its own, and judged once `quorum` of them have answered.
```

Above `[inputs]` the five comment lines go:

```toml
# TECH-SPEC §7.6 line 1038: each role that takes a model is a `<role>_model`
# key. `fanout_review_topology(responders=)` binds one Responder per role
# from `code_review.DEFAULT_ROLES` (security, performance, style,
# correctness, clarity). `judge` is a separate Responder. The daemon
# resolves each `<role>_model` string via _agent_models at POST time.
```

Above `[slots]` the two comment lines go:

```toml
# Piece H (sprint 230) reads these; sprint 231 ships the default reviewer
# bundle whose methodology fills the slot.
```

5. **`daily.manifest.toml`**. Old, its first eight lines:

```toml
# Application manifest — daily.
# Wraps session_topology (session/__init__.py:286). `runs = "session"` per
# §7.6: a daily-driver run opens as a standing session the user drives
# through /turn calls, NOT a one-shot topology that terminates. Every
# session-shaped input (workspace_shape, tools, per_turn, bundle) already
# lives on POST /api/session; `daily` reuses those, exposing only the
# `driver_model` here so the application catalog surfaces a working
# default the daemon can dispatch without additional configuration.
```

New:

```toml
# The application daily: a session that stays open and is driven turn by turn. It is opened with
# POST /api/session, which takes every other setting of a session.
```

6. **`pair_coding.manifest.toml`**. Old, its first five lines:

```toml
# Application manifest — pair_coding (composite).
# Two related sessions per TECH-SPEC §7.3: a builder session and a
# standing reviewer sub-agent. The reviewer's parent link
# names the builder's session_id; sprint 225b's cascade end/rm
# tears both down together.
```

New:

```toml
# The application pair_coding: a builder session and a reviewer session on one workspace. The
# reviewer's parent is the builder, so it ends and goes with it.
```

7. **`research_sweep.manifest.toml`**. Old, its first five lines:

```toml
# Application manifest — research_sweep.
# Wraps research_sweep_topology (research_sweep.py:155). Fans a reader
# over each document, runs a completeness critic over the findings, then
# synthesizes an answer to `question`. Empty document set fails at build
# time (§7.4 refuses silent no-answer).
```

New:

```toml
# The application research_sweep: a reader for each document, a critic of what the findings leave
# open, and one answer to `question`. `documents` is a list of objects with a `label` and a `text`;
# an empty list is refused.
```

Above `documents` the four comment lines go:

```toml
# The `documents` input is a list of {label, text} objects — passed
# through as-is to research_sweep_topology(documents=[(label, text)]).
# The daemon converts the JSON list-of-objects into the tuple shape the
# topology expects at POST /api/topology/research_sweep/run time.
```

8. The empty file:

```
git rm backend/applications/manifests/pair_coding.bundle/per-turn.md
```

### Content assertions

- No manifest changed but in its comments:

```
uv run --project . python -c '
import json, os, tomllib
from pathlib import Path
before = json.loads(Path(os.environ["TMPDIR"], "manifests-before.json").read_text())
assert before == {path.name: tomllib.loads(path.read_text()) for path in sorted(Path("backend/applications/manifests").glob("*.toml"))}
'
```

- `sh -c '! grep -nE "[Ss]print|§|TECH-SPEC|W[0-9]\.[0-9]|_topology \(" -r backend/applications/README.md backend/applications/manifests'`
- A comment stands at the top of a manifest and nowhere else:

```
sh -c '! awk "FNR == 1 { body = 0 } /^#/ { if (body) { print FILENAME \": \" FNR; found = 1 } next } { body = 1 } END { exit !found }" backend/applications/manifests/*.manifest.toml'
```

- `sh -c 'test -z "$(find backend/applications -type f -size 0)"'`
- `uv run --project . python -c 'from topologies.session.prompt_assembly.guidance_bundles.bundles import load_bundle; bundle = load_bundle("pair_coding"); assert bundle.methodology and bundle.style and bundle.per_turn == ""'`

### Command exit codes

- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python scripts/run_fanout_review.py --help` returns 0
- `uv run --project . python scripts/run_best_of_n_verified.py --help` returns 0
- `uv run --project . python scripts/run_research_sweep.py --help` returns 0
- `uv run --project . python -m pytest tests/orchestration/applications tests/orchestration/bundles tests/test_server_records_bundles.py tests/test_pair_coding_composite_225c.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_shipped_manifests.py` reads every manifest, and `test_shipped_bundles.py` loads every bundle.

## rules

- 8: a file says what it is, without sprints, sections or line numbers of files that have gone.
- The plan, "No empty files".

## done criteria

A reader finds what each application does, what it takes and what it records, and no file of the folder is empty.

## notes

The README told of the tool `delegate` at a path the code has left. The tool is no application; its row in `WORKING_AGREEMENT.md` describes it.

The README says the events the three topologies record. `example_topologies/` holds them in substrate, and each is asserted there.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] The texts of one folder, one concept.
