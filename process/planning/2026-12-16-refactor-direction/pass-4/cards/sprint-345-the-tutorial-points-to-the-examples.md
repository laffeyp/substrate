---
id: 345
status: pending
phase: 4
pass_kind: docs
---

# Sprint 345 — the tutorial points to the examples

## scope

`docs/tutorial.md` names `examples/pair_coding/` as the worked example of a Route, and its list of next steps leads to the examples and the walkthroughs as they are.

## prerequisites

- 170, 174 (pair coding and its command)
- 260 (the walkthroughs page)
- 322 (the examples' guide)
- 338 (the topology guide)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `docs/tutorial.md`
- `examples/pair_coding/topology.py`, as card 170 creates it
- `README.md`, its heading "All the parts"
- `tests/test_guides_import.py`

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- The programs of the tutorial and what they print do not change.

## artifact contract

### Files created

- none

### Files modified

- `docs/tutorial.md`

### Edits

Line numbers are those of the file at `2a33cd0b`.

**`docs/tutorial.md`**, line 3, its last two sentences. Old:

```markdown
New to the nine pieces? [The README](../README.md#the-nine-pieces) names them.
```

New:

```markdown
New to the parts? [The README](../README.md#all-the-parts) names them.
```

**`docs/tutorial.md`**, line 164, its last sentence. Old:

```markdown
The bundled `pair_coding` topology is the worked example — a navigator's suggestion Routed into the driver's next chunk.
```

New:

```markdown
`examples/pair_coding/topology.py` is the worked example: a navigator's suggestion is Routed into the driver's next chunk. From a checkout, `python -m examples.pair_coding` runs it.
```

**`docs/tutorial.md`**, lines 242 and 243. Old:

```markdown
- Packaging a topology as a reusable factory, running it from the CLI, dual-mode, and the bundled catalogue: `docs/adding-a-topology.md`.
- Worked reference topologies (ensemble + adjudicator, error cascade, composed code-synth) with real local-LLM runs: `docs/walkthroughs/README.md`.
```

New:

```markdown
- Packaging a topology as a reusable factory, running it from the CLI, dual-mode, and adding it to the examples: `docs/adding-a-topology.md`.
- Eighteen examples that run from the command line: `examples/README.md`.
- The three reference topologies (an ensemble with an adjudicator, an error cascade, code checked while it is written) with a live local model: `docs/walkthroughs/README.md`.
```

### Content assertions

- `sh -c '! grep -nE "bundled|the-nine-pieces" docs/tutorial.md'`
- `grep -q "^## All the parts$" README.md`
- `sh -c 'for p in examples/pair_coding/topology.py examples/README.md docs/adding-a-topology.md docs/walkthroughs/README.md; do test -f "$p" || exit 1; done'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/test_guides_import.py` returns 0

## observation contract

None; documentation.

## rules

- 16: the tutorial points to the example and does not repeat it.

## done criteria

Every link and path of the tutorial's last section leads to a file.

## notes

The README has no heading "The nine pieces"; its heading is "All the parts", so the link led nowhere.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
