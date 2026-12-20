---
id: 1089
status: pending
phase: 5
pass_kind: functional
---

# Sprint 1089 — nothing is lost since before the first pass

## scope

`scripts/offer_changes.toml` holds each name of `pass1-before-build` that is gone or has another name, beside the line of the plan that names the change. With it `scripts/compare_offers.py` finds nothing lost, and no default changed without a ruling, between that branch and the end of this pass.

## prerequisites

- 1088 (the program)
- 1090 (the defaults that went back)
- 1081, and every earlier card of substrate that changes an example topology, a command or an option

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/PASS-4.1.md`
- `scripts/compare_offers.py`

## signal contract

### Emits

- none; a list that a script reads

### Consumes

- the files under `context_files`

### Invariants

- An offer is in the list only if it is gone or renamed, and a successor is named only if it does what the old one did.

## artifact contract

### Files created

- `scripts/offer_changes.toml`

### Files modified

- none

### Edits

1. **`scripts/offer_changes.toml`**, new:

```toml
# The names of pass1-before-build that are gone or changed, for scripts/compare_offers.py.
#
# Each `line` stands word for word in the plan of the refactor,
# process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md.
# The line of a ruling on defaults, or on a new parameter, gives the reason itself.

[[ruling]]
line = "Removed; the Bus and the run read the Topology's parts directly"
[ruling.now]
"name Registration" = []

[[ruling]]
line = "Removed; what a View, Trigger or Route listens to is its own `on`"
[ruling.now]
"name Subscription" = []

[[ruling]]
line = "Each becomes a named class that holds its parts, as comment 31 settles for every topology"
[ruling.moved]
"best_of_n.best_of_n_fragment" = "best_of_n.BestOfN"
"code_review.code_review_topology" = "code_review.CodeReview"
"code_review.ci_configuration" = "code_review.ci_mode_topology"
"coding_flow.coding_flow_topology" = "coding_flow.CodingFlow"
"tool_loop.tool_loop_topology" = "tool_loop.ToolLoop"

[[ruling]]
line = "`ToolCallOrigin` and the `origin` field serve the session alone."
[ruling.now]
"field tool_loop.ToolCall.origin" = []
"field tool_loop.ToolResult.origin" = []

[[ruling]]
line = "**Each topology is a named class** (comment 31)"
[ruling.moved]
"adversarial_pair.adversarial_pair_topology" = "adversarial_pair.AdversarialPair"
"best_of_n_verified.best_of_n_verified_topology" = "best_of_n_verified.BestOfNVerified"
"code_evolution.code_evolution_topology" = "code_evolution.CodeEvolution"
"conversation.conversation_topology" = "conversation.Conversation"
"conversation.instrument" = "conversation.Instrument"
"debate.debate_topology" = "debate.Debate"
"fanout_review.fanout_review_topology" = "fanout_review.FanoutReview"
"game_of_life.game_of_life_topology" = "game_of_life.GameOfLife"
"intel_asymmetry.intel_asymmetry_topology" = "intel_asymmetry.IntelAsymmetry"
"natural_conversation.natural_conversation_topology" = "natural_conversation.NaturalConversation"
"pair_coding.pair_coding_topology" = "pair_coding.PairCoding"
"prisoners_dilemma.prisoners_dilemma_topology" = "prisoners_dilemma.PrisonersDilemma"
"recursive_decomposition.recursive_decomposition_topology" = "recursive_decomposition.RecursiveDecomposition"
"research_sweep.research_sweep_topology" = "research_sweep.ResearchSweep"
"spec_references.codesynth_composed_topology" = "code_synthesis.CodeSynthesis"
"spec_references.codesynth_inner_topology" = "code_synthesis.CheckedWriting"
"spec_references.ensemble_topology" = "ensemble.Ensemble"
"spec_references.pipeline_topology" = "pipeline.Pipeline"

[[ruling]]
line = "One folder per example with its own `__main__.py`"
[ruling.moved]
"ci_configurations.game_of_life_with_glider" = "game_of_life.glider_topology"
"ci_configurations.natural_conversation_with_instruments" = "natural_conversation.ci_mode_topology"
"ci_configurations.natural_conversation_without_instruments" = "natural_conversation.bare_topology"
"ci_configurations.pair_coding_chunked" = "pair_coding.given_code_topology"
"ci_configurations.recursive_decomposition_with_depth_two" = "recursive_decomposition.ci_mode_topology"
"spec_references.Adjudicate" = "ensemble.Adjudicate"
"spec_references.ArtifactReady" = "code_synthesis.ArtifactReady"
"spec_references.BadEmission" = "pipeline.BadEmission"
"spec_references.Candidate" = "ensemble.Candidate"
"spec_references.CodeChunk" = "code_synthesis.CodeChunk"
"spec_references.Declaration" = "code_synthesis.Declaration"
"spec_references.FailureReason" = "pipeline.FailureReason"
"spec_references.OperatorOverride" = "pipeline.OperatorOverride"
"spec_references.OuterArtifact" = "code_synthesis.OuterArtifact"
"spec_references.Recovered" = "pipeline.Recovered"
"spec_references.RetryExhausted" = "pipeline.RetryExhausted"
"spec_references.Row" = "pipeline.Row"
"spec_references.Transformed" = "pipeline.Transformed"
"spec_references.Verdict" = "ensemble.Verdict"

[[ruling]]
line = "All but game_of_life call a model, and none lets the user choose which."
[ruling.now]
"parameter adversarial_pair.AdversarialPair.finder_model" = ["parameter adversarial_pair.AdversarialPair.finder"]
"parameter adversarial_pair.AdversarialPair.walkthrough" = ["parameter adversarial_pair.AdversarialPair.finder", "parameter adversarial_pair.AdversarialPair.writer"]
"parameter adversarial_pair.AdversarialPair.writer_model" = ["parameter adversarial_pair.AdversarialPair.writer"]
"parameter conversation.Conversation.responders" = ["parameter conversation.Conversation.speakers"]
"parameter debate.Debate.model" = ["parameter debate.Debate.con", "parameter debate.Debate.pro"]
"parameter debate.Debate.walkthrough" = ["parameter debate.Debate.con", "parameter debate.Debate.pro"]
"parameter fanout_review.FanoutReview.responders" = ["parameter fanout_review.FanoutReview.reviewers"]
"parameter intel_asymmetry.IntelAsymmetry.model" = ["parameter intel_asymmetry.IntelAsymmetry.humint", "parameter intel_asymmetry.IntelAsymmetry.sigint"]
"parameter intel_asymmetry.IntelAsymmetry.walkthrough" = ["parameter intel_asymmetry.IntelAsymmetry.humint", "parameter intel_asymmetry.IntelAsymmetry.sigint"]
"parameter natural_conversation.NaturalConversation.model" = ["parameter natural_conversation.NaturalConversation.first", "parameter natural_conversation.NaturalConversation.second"]
"parameter natural_conversation.NaturalConversation.walkthrough" = ["parameter natural_conversation.NaturalConversation.first", "parameter natural_conversation.NaturalConversation.second"]
"parameter pair_coding.PairCoding.driver_model" = ["parameter pair_coding.PairCoding.driver"]
"parameter pair_coding.PairCoding.navigator_model" = ["parameter pair_coding.PairCoding.navigator"]
"parameter pipeline.Pipeline.transform_model" = ["parameter pipeline.Pipeline.transformer"]
"parameter prisoners_dilemma.PrisonersDilemma.model" = ["parameter prisoners_dilemma.PrisonersDilemma.alpha", "parameter prisoners_dilemma.PrisonersDilemma.bravo"]
"parameter prisoners_dilemma.PrisonersDilemma.walkthrough" = ["parameter prisoners_dilemma.PrisonersDilemma.alpha", "parameter prisoners_dilemma.PrisonersDilemma.bravo"]
"parameter recursive_decomposition.RecursiveDecomposition.solver_model" = ["parameter recursive_decomposition.RecursiveDecomposition.solver"]

[[ruling]]
line = "every function and class a card writes or rewrites meets rules 11 to 21, rule 12 (use what exists) and rule 17 (names) in every pass"
[ruling.moved]
"spec_references.TypecheckOk" = "code_synthesis.DeclarationChecked"
[ruling.now]
"field code_evolution.Spawn.parent_ids" = ["field code_evolution.Program.gen", "field code_evolution.Program.slot"]
"field code_synthesis.DeclarationChecked.ok" = ["field code_synthesis.DeclarationChecked.is_valid"]
"parameter code_evolution.CodeEvolution.cost_fn" = ["parameter code_evolution.CodeEvolution.cost"]
"parameter code_evolution.CodeEvolution.max_gens" = ["parameter code_evolution.CodeEvolution.selection"]
"parameter code_evolution.CodeEvolution.n" = ["parameter code_evolution.CodeEvolution.candidates"]
"parameter code_evolution.CodeEvolution.patience" = ["parameter code_evolution.CodeEvolution.selection"]
"parameter code_evolution.CodeEvolution.select_k" = ["parameter code_evolution.CodeEvolution.selection"]
"parameter code_synthesis.CheckedWriting.chunks" = ["parameter code_synthesis.CheckedWriting.writing"]
"parameter code_synthesis.CheckedWriting.deterministic" = ["parameter code_synthesis.CheckedWriting.writing"]
"parameter code_synthesis.CodeSynthesis.chunks" = ["parameter code_synthesis.CodeSynthesis.writing"]
"parameter code_synthesis.CodeSynthesis.deterministic" = ["parameter code_synthesis.CodeSynthesis.writing"]
"parameter code_synthesis.CodeSynthesis.inner_root" = ["parameter code_synthesis.CodeSynthesis.inner_record"]
"parameter conversation.Conversation.max_rounds" = ["parameter conversation.Conversation.rounds"]
"parameter conversation.Instrument.factory" = ["parameter conversation.Instrument.body"]
"parameter conversation.Instrument.into" = ["parameter conversation.Instrument.routes"]
"parameter conversation.Instrument.via" = ["parameter conversation.Instrument.routes"]
"parameter debate.Debate.max_rounds" = ["parameter debate.Debate.rounds"]
"parameter fanout_review.FanoutReview.ref" = ["field fanout_review.ReviewSubject.ref"]
"parameter fanout_review.FanoutReview.repo" = ["parameter fanout_review.FanoutReview.subject"]
"parameter game_of_life.GameOfLife.initial" = ["parameter game_of_life.GameOfLife.first"]
"parameter intel_asymmetry.IntelAsymmetry.max_rounds" = ["parameter intel_asymmetry.IntelAsymmetry.rounds"]
"parameter natural_conversation.NaturalConversation.max_rounds" = ["parameter natural_conversation.NaturalConversation.rounds"]
"parameter pipeline.Pipeline.fault_row" = ["parameter pipeline.Pipeline.faults"]
"parameter pipeline.Pipeline.hard_fault_row" = ["parameter pipeline.Pipeline.faults"]
"parameter pipeline.Pipeline.malformed_row" = ["parameter pipeline.Pipeline.faults"]
"parameter prisoners_dilemma.PrisonersDilemma.max_rounds" = ["parameter prisoners_dilemma.PrisonersDilemma.rounds"]
"parameter recursive_decomposition.RecursiveDecomposition.max_depth" = ["parameter recursive_decomposition.RecursiveDecomposition.depth", "parameter recursive_decomposition.RecursiveDecomposition.depth_budget"]
"parameter recursive_decomposition.RecursiveDecomposition.root_task" = ["parameter recursive_decomposition.RecursiveDecomposition.task"]
"parameter recursive_decomposition.RecursiveDecomposition.runaway" = ["parameter recursive_decomposition.RecursiveDecomposition.depth", "parameter recursive_decomposition.RecursiveDecomposition.depth_budget"]

[[ruling]]
line = "The same value, written another way: no instruments, and the first prompt of the suite."
[ruling.defaults]
"parameter natural_conversation.NaturalConversation.instruments" = "()"
"option research/scripts/agency_assay.py --task" = "AGENCY_SUITE[0].prompt"

[[ruling]]
line = "It was required, and may be left out."
[ruling.defaults]
"parameter conversation.Instrument.deterministic" = "False"

[[ruling]]
line = "Every reviewer the caller gives; the five names run when the five are given."
[ruling.defaults]
"parameter fanout_review.FanoutReview.roles" = "None"

[[ruling]]
line = "The texts are `code` now; `chunks` is another parameter with the old name, the number of parts."
[ruling.defaults]
"parameter pair_coding.PairCoding.chunks" = "3"

[[ruling]]
line = "The function knew its own stand-ins; the caller hands the Responders in now, and says what they are."
[ruling.new]
"parameter debate.Debate.deterministic" = "False"
"parameter intel_asymmetry.IntelAsymmetry.deterministic" = "False"
"parameter natural_conversation.NaturalConversation.deterministic" = "False"
"parameter prisoners_dilemma.PrisonersDilemma.deterministic" = "False"
```

2. The comparison. Its output goes into `CLOSE.md` of the pass, as the plan's gate asks:

```
uv run --locked --extra dev --python 3.12 python scripts/compare_offers.py pass1-before-build HEAD scripts/offer_changes.toml
```

### Content assertions

- Each line is in the plan, word for word, but for the reasons of the defaults and the new parameters:

```
uv run --locked --extra dev --python 3.12 python -c '
import tomllib
from pathlib import Path
plan = Path("process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md").read_text()
for ruling in tomllib.loads(Path("scripts/offer_changes.toml").read_text())["ruling"]:
    is_of_a_default = ruling.keys() <= {"line", "defaults", "new"}
    assert is_of_a_default or ruling["line"] in plan, ruling["line"]
'
```

- The list hides nothing: without it the same comparison fails.

```
sh -c 'empty="$(mktemp)"; echo "ruling = []" > "$empty"; uv run --locked --extra dev --python 3.12 python scripts/compare_offers.py pass1-before-build HEAD "$empty" >/dev/null; test $? -eq 1'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python scripts/compare_offers.py pass1-before-build HEAD scripts/offer_changes.toml` returns 0
- `git merge-base --is-ancestor origin/main pass1-before-build` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/scripts/test_compare_offers.py` returns 0

## observation contract

The comparison prints every changed name under its line, then the number of offers before and of the changes named, and no line that begins with `LOST` or `CHANGED`.

## rules

- 12: the list is read by the program of card 1088, and no second one is written.
- 16: each change stands once, beside its reason.

## done criteria

Of what `pass1-before-build` offered, nothing is gone without a successor but `Registration`, `Subscription` and the field `origin`, which the plan names, and no default differs that no ruling names.

## notes

The `main` of the plan's gate is the published one, `origin/main` (`3e5e040c`), an ancestor of `pass1-before-build`. The local branch `main` (`47c5d0ed`) is not named, because it holds the first run of pass 1, which was not used.

Card 1090 puts back the defaults that pass 4 changed without a reason. Those that stand have their ruling here, with the reason for its line. `DECK-closing-a.md`, "The defaults that differ", gives the place of each.

The Responders, `writing` and the fields of `ReviewSubject` are required where the old functions had a default. They stand under the plan's sentence about the choice of a model and its general rule, and the command of the fan-out review keeps `HEAD~1`.

If the comparison prints a line that begins with `LOST`, something that an earlier card should have kept is gone, or an earlier card chose another name than its text says. A line that begins with `CHANGED` is a default on which nobody has ruled. The builder stops there and reports the line (E4); no ruling is written to make the command pass.

Three kinds of change have a successor and not a name of their own in the plan:

- A model was chosen by a name and a switch, `walkthrough`, and the topology made its own Responder. A caller hands the Responder in now, and the command takes `--model`.
- `Spawn.parent_ids` named the parents of a program. `Spawn.parents` holds the programs themselves now, each with its `gen` and `slot`, so the pair stands there.
- `runaway` made a solver go on splitting past `max_depth`. `depth` says how deep the solver splits and `depth_budget` where it is stopped, so a `depth` above the budget is that case.

Two commands of `pass1-before-build` were modules outside `substrate`: the score of a conversation, which is `python -m example_topologies.conversation.score`, and the walkthrough of the three reference topologies, whose three cases are the commands of `ensemble`, `pipeline` and `code_synthesis` with `--model`. Neither declared its arguments in a form the program reads but the score, whose `--rule` stays; both were compared by reading.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
