# Deck: docs-api-forms, cards 191–220

The group is the 4 files `CHUNKS.md` lists under "docs-api-forms", all in substrate. The cards are written against substrate `28293b028699a7db3a0574d8cacfc354aff6256b` at inventory time and substrate-ui `f188eacc`. Cards 203–220 are unused. Every card of this block runs only after the src group (`DECK-src.md`, cards 001–040) has built: the fourteen deprecated modules are gone, `src/substrate/__init__.py` exports only the new forms, and `Topology` / `RunStarted` match `FORM-substrate.md` "Names that leave modules that stay".

## Concerns from the plan (pass 6)

Remove every form deprecated in pass 3; amend `docs/api.md` and the forms; drop import-linter and tree references to deleted modules. `Runtime.run` on a held `Runtime` stays (`T0.md`). Specs are other groups.

## Inventory

### Search: deprecated API names in `docs/api.md`

Command (substrate repo root, commit `28293b028699a7db3a0574d8cacfc354aff6256b`):

```
git grep -nE 'TopologyBuilder|as_fragment|append_at_rest|ExternalEvent|Embedded\.|embedded_substrate|EmbeddedInput|Fragment\(|ProducerNotFound[^E]|SequenceOutOfRange[^E]|UnsupportedFrameVersion[^E]|EmbeddedRunFailed[^E]|InnerRootRequired[^E]|baseline=\{\}|external=\(\)' -- docs/api.md
```

Output: lines 26, 39, 41–43, 87, 127–133, 143–149, 365–385, 746–749, 769, 771–849 (see group file read).

### Search: deleted modules in `pyproject.toml`

```
git grep -nE 'substrate\.(runtime|producer\.(definition|embedded|failure)|view\.definition|predicate\.definition|trigger\.definition|topology\.(builder|definition))' -- pyproject.toml
```

12 matches on lines 228–229, 246–278, 281, 334, 341.

### Search: pass-6 tree/module narrative in `FORM-substrate.md`

```
git grep -nE 'runtime/|definition\.py|embedded\.py|failure\.py|topology/builder|substrate\.runtime|producer\.embedded' -- process/planning/2026-12-16-refactor-direction/FORM-substrate.md
```

Matches throughout target tree, package section, layers paragraph, and "What pass 6 changes".

### Search: `FORM-substrate-ui.md` pass 6

```
git grep -n 'pass 6|append_at_rest' -- process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md
```

Lines 3, 297–303, 316–318.

### Probes

None.

## Instances → cards

| Path | Line(s) | What is there | Card |
| --- | --- | --- | --- |
| `pyproject.toml` | 228–229 | layers name `producer.embedded`, `*.definition`, `topology.builder`, `substrate.runtime` | 266 edits; 191 asserts after 266 |
| `pyproject.toml` | 246–278, 281, 334, 341 | forbidden / production `source_modules` name deleted packages | 266 edits; 191 asserts after 266 |
| `FORM-substrate.md` | 7–11, 606 | package text and layers paragraph name old paths | 192 |
| `FORM-substrate.md` | 116–165 | "What pass 6 changes" still written as before the build | 192 |
| `FORM-substrate-ui.md` | 316–318 | "What pass 6 changes" before pass-6 close | 193 |
| `docs/api.md` | 22–43 | `Topology` with `baseline`/`external`, deprecated `as_fragment`, `TopologyBuilder` section | 194 |
| `docs/api.md` | 117–126 | `Runtime` deprecated `run`/`resume`/`inject_event` | 195 |
| `docs/api.md` | 127–149 | `ExternalEvent`, `append_at_rest` | 196 |
| `docs/api.md` | 336–385 | `Embedded*`, `embedded_substrate` | 197 |
| `docs/api.md` | 743–749 | `Fragment` | 198 |
| `docs/api.md` | 233–251 | deprecated projection `View` classes | 199 |
| `docs/api.md` | 85–87 | callable-alias `Predicate` deprecated | 200 |
| `docs/api.md` | 621–627, 33–34 | `RunStarted.baseline`, `includes` baseline wording | 200 |
| `docs/api.md` | 771–849 | nine error names without `Error` | 201 |
| `docs/api.md` | 60, 569, 640–643, 769 | cross-references to removed paths | 202 |

## Cross-package

| File | Change | Owner |
| --- | --- | --- |
| `FORM-substrate.md` target tree lines for the fourteen removed modules | each line deleted with its module | `DECK-src.md` (checklist F4) |
| `src/substrate/**` | code the API describes | `DECK-src.md` |

This deck does not edit the target tree block except in narrative under "What pass 6 changes" (completion wording).

## Card table

| NNN | slug | kind | files | prerequisites |
| --- | --- | --- | --- | --- |
| 191 | import-contracts-name-no-deleted-module | docstring | none (grep after 266) | 266 |
| 192 | form-substrate-documents-pass-six-close | docstring | `FORM-substrate.md` | 040 |
| 193 | form-substrate-ui-documents-pass-six-close | docstring | `FORM-substrate-ui.md` | 040 |
| 194 | api-topology-matches-the-class | finish | `docs/api.md` | 040 |
| 195 | api-runtime-keeps-held-run-only | finish | `docs/api.md` | 194 |
| 196 | api-drops-external-event-path | remove | `docs/api.md` | 195 |
| 197 | api-drops-embedded-composition | remove | `docs/api.md` | 196 |
| 198 | api-drops-fragment | remove | `docs/api.md` | 197 |
| 199 | api-drops-deprecated-projection-views | remove | `docs/api.md` | 198 |
| 200 | api-predicate-and-run-started | finish | `docs/api.md` | 199 |
| 201 | api-errors-end-in-error | finish | `docs/api.md` | 200 |
| 202 | api-cross-references-match-code | finish | `docs/api.md` | 201 |

## Coverage

Every inventory instance maps to one card. `pyproject.toml` contract strings: 266 owns the edit; 191 is the grep after 266 (coverage R3). No instance has two edits. Card 023 no longer edits `pyproject.toml`.

## Gaps filled

| Gap | Ground |
| --- | --- |
| 191 quoted pre-pass-6 layers and named prereq 040 | Src block ends at 024; 266 edits those strings before the first module deletion. R3: one instance, one edit. |