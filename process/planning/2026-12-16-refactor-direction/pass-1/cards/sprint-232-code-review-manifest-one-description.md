# Sprint 232 — the code_review manifest opens with one description and holds no other comment

```yaml
---
id: 232
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring (the TOML file's description). Written against substrate `fbddbee4`. No card before this one changes the file.

## scope

In `src/substrate/examples/manifests/code_review.manifest.toml`, replace the four-line header comment (which cites `fanout_review.py:91`, a line that is no longer the function, and §7.1) with one comment line saying what the file is, and remove the five-line comment above `[inputs]` (which cites "TECH-SPEC §7.6 line 1038") and the two-line comment above `[slots]` (which cites "Piece H (sprint 230)" and "sprint 231"). The property to check: the file has exactly one comment line, line 1, and parses to the same TOML data as before.

## prerequisites

- none. Deck order: after 231.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/manifests/code_review.manifest.toml` (33 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- No key or value changes: the parsed TOML is equal before and after.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/manifests/code_review.manifest.toml`

### Steps

1. Before the change, run `python3 -c "import tomllib,json;print(json.dumps(tomllib.load(open('src/substrate/examples/manifests/code_review.manifest.toml','rb')),sort_keys=True))" > /tmp/cr-before.json`.

2. Replace lines 1–4.

   Old:

```toml
# Application manifest — code_review.
# Wraps fanout_review_topology (fanout_review.py:91). fanout_review is the
# outer wrapper over code_review_topology that adds `changed_files(repo, ref)`
# and emits a ReviewSubject event before the review fires (per §7.1).
```

   New:

```toml
# The code_review application: its inputs, their defaults, its output and its slots.
```

3. Remove the five comment lines that were lines 11–15, between the blank line after `default_bundle = "reviewer"` and `[inputs]`.

   Old:

```toml
# TECH-SPEC §7.6 line 1038: each role that takes a model is a `<role>_model`
# key. `fanout_review_topology(responders=)` binds one Responder per role
# from `code_review.DEFAULT_ROLES` (security, performance, style,
# correctness, clarity). `judge` is a separate Responder. The daemon
# resolves each `<role>_model` string via _agent_models at POST time.
```

   New: nothing; `[inputs]` follows the blank line directly.

4. Remove the two comment lines that were lines 30–31, between the blank line after `kind = "review-transcript"` and `[slots]`.

   Old:

```toml
# Piece H (sprint 230) reads these; sprint 231 ships the default reviewer
# bundle whose methodology fills the slot.
```

   New: nothing; `[slots]` follows the blank line directly.

   The file becomes 23 lines:

```toml
# The code_review application: its inputs, their defaults, its output and its slots.

name = "code_review"
description = "Fan-out review of a repo diff by N reviewer models with a judge quorum."
runs = "one-shot"
default_bundle = "reviewer"

[inputs]
repo = {type = "string"}
ref = {type = "string", default = "HEAD~1"}
quorum = {type = "integer", default = 3}
security_model = {type = "string", default = "kimi-k2.6:cloud"}
performance_model = {type = "string", default = "kimi-k2.6:cloud"}
style_model = {type = "string", default = "kimi-k2.6:cloud"}
correctness_model = {type = "string", default = "kimi-k2.6:cloud"}
clarity_model = {type = "string", default = "kimi-k2.6:cloud"}
judge_model = {type = "string", default = "claude"}

[output]
kind = "review-transcript"

[slots]
methodology = {default = "bundle:methodology"}
```

### Content assertions

- `test "$(grep -c '^#' src/substrate/examples/manifests/code_review.manifest.toml)" = 1` returns 0.
- `sed -n 1p src/substrate/examples/manifests/code_review.manifest.toml` prints `# The code_review application: its inputs, their defaults, its output and its slots.`
- `sh -c "! grep -qiE '§|\.py:[0-9]|sprint|piece h' src/substrate/examples/manifests/code_review.manifest.toml"` returns 0.
- `test "$(wc -l < src/substrate/examples/manifests/code_review.manifest.toml | tr -d ' ')" = 23` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `sh -c "python3 -c \"import tomllib,json;print(json.dumps(tomllib.load(open('src/substrate/examples/manifests/code_review.manifest.toml','rb')),sort_keys=True))\" | diff /tmp/cr-before.json -"`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_installed_public_examples.py -q`

The card changes no Python file, so it runs no `ruff` or `mypy` command (direction 25).

## observation contract

- The `diff` prints nothing: the data is unchanged. The pytest command reports `1 passed`; its probe parses this manifest and checks its `name`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The manifest opens with one comment saying what it is, holds no other comment, parses to the same data, and every command above returns 0.

## notes

- `process/WORKING_AGREEMENT.md:11`: "A file may open with one description of what it is. There is no other comment in it." Deck Settled 3 (this deck).
- The old header's `fanout_review.py:91` is stale: line 91 of `src/substrate/examples/fanout_review.py` at `fbddbee4` is `        linger_seconds=linger_seconds,`.
- substrate-ui's `launch/catalog.py` reads the manifests with `tomllib`, which drops comments.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
