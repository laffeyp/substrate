# Sprint 233 — the research_sweep manifest opens with one description and holds no other comment

```yaml
---
id: 233
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring (the TOML file's description). Written against substrate `fbddbee4`. No card before this one changes the file.

## scope

In `src/substrate/examples/manifests/research_sweep.manifest.toml`, replace the five-line header comment (which cites `research_sweep.py:155`, a line that is no longer the function, and §7.4) with one comment line saying what the file is, and remove the four-line comment above `documents`. The property to check: the file has exactly one comment line, line 1, and parses to the same TOML data as before.

## prerequisites

- none. Deck order: after 232.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/manifests/research_sweep.manifest.toml` (23 lines)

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

- `src/substrate/examples/manifests/research_sweep.manifest.toml`

### Steps

1. Before the change, run `python3 -c "import tomllib,json;print(json.dumps(tomllib.load(open('src/substrate/examples/manifests/research_sweep.manifest.toml','rb')),sort_keys=True))" > /tmp/rs-before.json`.

2. Replace lines 1–5.

   Old:

```toml
# Application manifest — research_sweep.
# Wraps research_sweep_topology (research_sweep.py:155). Fans a reader
# over each document, runs a completeness critic over the findings, then
# synthesizes an answer to `question`. Empty document set fails at build
# time (§7.4 refuses silent no-answer).
```

   New:

```toml
# The research_sweep application: its inputs, their defaults and its output.
```

3. Remove the four comment lines that were lines 13–16, between `question = {type = "string"}` and `documents = {type = "array"}`.

   Old:

```toml
# The `documents` input is a list of {label, text} objects — passed
# through as-is to research_sweep_topology(documents=[(label, text)]).
# The daemon converts the JSON list-of-objects into the tuple shape the
# topology expects at POST /api/topology/research_sweep/run time.
```

   New: nothing; `documents = …` follows `question = …` directly.

   The file becomes 15 lines:

```toml
# The research_sweep application: its inputs, their defaults and its output.

name = "research_sweep"
description = "Fan reader across documents, critique, synthesize answer to a question."
runs = "one-shot"

[inputs]
question = {type = "string"}
documents = {type = "array"}
reader_model = {type = "string", default = "kimi-k2.6:cloud"}
critic_model = {type = "string", default = "claude"}
synthesizer_model = {type = "string", default = "claude"}

[output]
kind = "synthesis"
```

### Content assertions

- `test "$(grep -c '^#' src/substrate/examples/manifests/research_sweep.manifest.toml)" = 1` returns 0.
- `sed -n 1p src/substrate/examples/manifests/research_sweep.manifest.toml` prints `# The research_sweep application: its inputs, their defaults and its output.`
- `sh -c "! grep -qE '§|\.py:[0-9]' src/substrate/examples/manifests/research_sweep.manifest.toml"` returns 0.
- `test "$(wc -l < src/substrate/examples/manifests/research_sweep.manifest.toml | tr -d ' ')" = 15` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `sh -c "python3 -c \"import tomllib,json;print(json.dumps(tomllib.load(open('src/substrate/examples/manifests/research_sweep.manifest.toml','rb')),sort_keys=True))\" | diff /tmp/rs-before.json -"`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_installed_public_examples.py -q`

The card changes no Python file, so it runs no `ruff` or `mypy` command (direction 25).

## observation contract

- The `diff` prints nothing: the data is unchanged. The pytest command reports `1 passed`; its probe parses this manifest and checks its `name`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The manifest opens with one comment saying what it is, holds no other comment, parses to the same data, and every command above returns 0.

## notes

- `process/WORKING_AGREEMENT.md:11`: "A file may open with one description of what it is. There is no other comment in it." Deck Settled 3 (this deck).
- The old header's `research_sweep.py:155` is stale: line 155 of `src/substrate/examples/research_sweep.py` at `fbddbee4` is `    def synthesis_failed(inp: Any, exc: Exception) -> Synthesis:`.
- substrate-ui's `launch/catalog.py` reads the manifests with `tomllib`, which drops comments.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
