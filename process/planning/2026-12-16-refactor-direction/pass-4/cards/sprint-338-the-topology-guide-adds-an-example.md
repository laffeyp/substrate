---
id: 338
status: pending
phase: 4
pass_kind: docs
---

# Sprint 338 — the topology guide shows how to add an example

## scope

`docs/adding-a-topology.md` names the new examples where it named the old ones, and its section on the catalogue says how an example is added: its folder, its named class, its record and its tests.

## prerequisites

- 110, 118, 119, 122 (the conversation engine and the debate, which the guide points to)
- 232 (the pipeline's command)
- 322 (the examples' guide)
- 333 (the record script)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `docs/adding-a-topology.md`
- `examples/README.md`, as card 322 creates it
- `process/planning/2026-12-16-refactor-direction/RUNBOOK.md`, "How a Topology is written"
- `tests/test_guides_import.py`

## signal contract

### Emits

- none — documentation

### Consumes

- the files under `context_files`

### Invariants

- The guide's program, `review_poll.py`, does not change.

## artifact contract

### Files created

- none

### Files modified

- `docs/adding-a-topology.md`

### Edits

Line numbers are those of the file at `2a33cd0b`.

**`docs/adding-a-topology.md`**, line 3, its second and third sentences. Old:

```markdown
This guide is the next step: writing a real topology as a `Topology` value behind a factory function, running it from the CLI, making it dual-mode (deterministic in CI, real models in a walkthrough), and adding it to the bundled catalogue. It walks the exact path the shipped topologies take.
```

New:

```markdown
This guide is the next step: writing a real topology as a `Topology` value behind a factory function, running it from the CLI, making it dual-mode (deterministic in CI, real models beside it), and adding it to the examples.
```

**`docs/adding-a-topology.md`**, line 153, its last sentence. Old:

```markdown
Product spec §8 requires every topology to be **dual-mode**: the same topology, handed real models, demonstrates what it exists for.
```

New:

```markdown
Product spec §8 requires every reference topology to be **dual-mode**: the same topology, handed real models, demonstrates what it exists for. Every example that calls a model is held to the same.
```

**`docs/adding-a-topology.md`**, line 164, its last sentence. Old:

```markdown
`src/substrate/examples/spec_references/walkthrough.py` runs the three reference topologies for real.
```

New:

```markdown
[The walkthroughs](walkthroughs/README.md) run the three reference topologies with a live model.
```

**`docs/adding-a-topology.md`**, from line 168 to line 176, the section "Add it to the catalogue". Old:

```markdown
## Add it to the catalogue

A topology is run by its module path: `substrate run --topology-module path/to/review_poll.py:review_poll_topology`, where the attribute is a `Topology` value. To ship it as an example, add a zero-argument factory returning the CI-configured `Topology` to `CI_CONFIGURATIONS` in `src/substrate/examples/ci_configurations.py`. That dict is the single source: the committed CI record and `substrate run --topology-module src/substrate/examples/ci_configurations.py:review_poll` come from the same factory.

Three mechanical steps follow, mirroring every shipped topology.

1. **Commit a CI record.** `uv run python scripts/gen_topology_records.py` regenerates the deterministic `ci_mode.record` of each example from `src/substrate/examples/ci_configurations.py`, beside the example. The record embeds per-run ULIDs and timestamps, so its bytes change every regeneration; equivalence is by D-8, not byte identity — the tests check structure, not bytes.
2. **Add a test.** Run the topology and assert the record with the shipped helpers: `assert_event(rec, "Summary")`, `assert_sequence(...)`. Or read events directly as the conformance tests do. Assert substance — the claim happened — not just that an event exists.
3. **If it runs real models**, add a gated walkthrough demo (see `tests/examples/test_real_model_demos.py`). It skips when the model is absent, hard-fails when the model is present but the claim is not demonstrated, and verifies the claim from the record with a deterministic predicate. Never an LLM-as-judge.
```

New:

````markdown
## Add it to the examples

A topology of one's own is run by its module path, `substrate run --topology-module path/to/review_poll.py:topology`, where the attribute is a `Topology` value. An example is a folder of the repository's [`examples/`](../examples/README.md) and runs by its own command, `python -m examples.<name>`. `examples/debate/` is a small one to copy.

1. **Write the topology as a named class.** `topology.py` holds `class ReviewPoll(Topology)`. Its `__init__` takes the topology's own parameters, the Responders among them, builds the parts and hands them to `super().__init__(...)`. It opens no file and chooses no model. `__init__.py` imports the class and its public events.
2. **Put the prompts in files.** Each is a Jinja2 template in `templates/`, and the class is handed the environment that reads them, `prompt_environment` of `examples/prompts.py`.
3. **Give it its command.** `command_line.py` holds the arguments and `main()`. `--root`, which every example takes, and `--model`, which one that calls a model takes, come from `examples/command_line.py`, and the model a name stands for from `examples/responders.py`. `__main__.py` calls `main()`.
4. **Commit a CI record.** `ci_configuration.py` offers `RUNS`, the runs on deterministic stand-ins, and `RECORDS`, the folder of their records. `uv run python scripts/gen_topology_records.py examples.<name>` writes them. The record holds run ids, instance ids and times, so its bytes change with every run; equivalence is by D-8, not byte identity, and a test compares a fresh run with the committed record that way.
5. **Test what it claims.** The tests are in `tests/examples/<name>/`. Run the topology and read its record. Assert substance, that the claim happened, and not only that an event exists.
6. **If it calls a model, test it with one.** `test_real_model.py` is marked `realmodel`. It skips when the model is absent, fails when the model is present and the claim is not shown, and reads the claim from the record with a deterministic check. Never an LLM-as-judge.

Then the folder takes its line in `__all__` of `examples/__init__.py`, its row in `examples/README.md` and its branch in the tree that `tests/test_structure.py` reads.
````

**`docs/adding-a-topology.md`**, in the list "Where to look". Old:

```markdown
- `src/substrate/examples/ci_configurations.py` — the CI configuration of each example, and how a record is regenerated.
```

New:

```markdown
- `examples/README.md` — the examples, their commands and their records.
- `examples/pipeline/topology.py` — a named class with a retry, a Route, a pause and an input Producer.
```

**`docs/adding-a-topology.md`**, the last line. Old:

```markdown
- `docs/specs/product_spec/draft7.md` §8 — the dual-mode discipline, normatively.
```

New:

```markdown
- `docs/specs/product_spec/draft8.md` §8 — the dual-mode discipline, normatively.
```

### Content assertions

- `sh -c '! grep -nE "ci_configurations|spec_references|src/substrate/examples|test_real_model_demos|draft7" docs/adding-a-topology.md'`
- `sh -c 'for p in examples/README.md examples/debate examples/prompts.py examples/command_line.py examples/responders.py examples/pipeline/topology.py tests/examples/debate/test_real_model.py docs/walkthroughs/README.md docs/specs/product_spec/draft8.md; do test -e "$p" || exit 1; done'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/test_guides_import.py` returns 0

## observation contract

None; documentation.

## rules

- 11: the guide says what each file of an example is for, and points to one instead of quoting it.

## done criteria

A reader can add an example by the six steps, and every path they name exists.

## notes

The old text gave the attribute as `review_poll_topology`; the guide's program calls it `topology`. `draft8.md` is the latest product spec, and its section 8 is the one on the reference topologies.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
