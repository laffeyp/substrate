# Sprint 179 — the two lexicon build scripts open with one plain sentence

```yaml
---
id: 179
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes either file.

## scope

Replace the module docstrings of `scripts/build_lexicon_kobak.py` (which cites sprint 303 and names `scripts/03-figures.ipynb`, a file of the authors' repository, not of this one) and `scripts/build_lexicon_liwc2007.py` (which cites sprint 303) with one plain sentence each, saying what the script does. The property to check: each file's module docstring is one line, equal to the sentence below, and both files still parse and pass `ruff`.

## prerequisites

- none (deck order: after 178)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `scripts/build_lexicon_kobak.py` (124 lines)
- `scripts/build_lexicon_liwc2007.py` (119 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change. The constants that carry the sources (`COMMIT`, `REPO`, `SHA256`, `COPY`) and the `construction` strings the scripts write into the lexicons, which name `scripts/03-figures.ipynb` as the authors' notebook, stay. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `scripts/build_lexicon_kobak.py`
- `scripts/build_lexicon_liwc2007.py`

### Steps

1. In `scripts/build_lexicon_kobak.py`, replace lines 3–16.

   Old:

```python
"""Rebuild the Kobak excess-style lexicons from the authors' published data (sprint 303).

Kobak, González-Márquez, Horvát & Lause (2025), "Delving into LLM-assisted writing in biomedical
publications through excess vocabulary", Science Advances 11(27), eadt3813. Data and code:
github.com/berenslab/llm-excess-vocab (MIT), commit 53db991a. This script repeats the selection in
`scripts/03-figures.ipynb` cells 2, 3, 7, 12 and 25-26 in plain Python and writes two lexicons:

- `kobak_style_2024_rare.toml`: the 2024 excess words annotated "style" with 2024 frequency below
  0.02, the paper's set of 291 (supplementary figure S6);
- `kobak_style_2024.toml`: all 379 excess style words of 2024.

Usage: build_lexicon_kobak.py <yearly-counts.csv.gz> <excess_words.csv> <out_dir>
Both inputs come from the repository's `results/` folder at the commit above.
"""
```

   New:

```python
"""Builds the two Kobak excess-style lexicons from the authors' published data."""
```

   The file is then 111 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `scripts/build_lexicon_liwc2007.py`, replace lines 3–12.

   Old:

```python
"""Write the LIWC2007 categories the language measures use (sprint 303).

Pennebaker, Booth & Francis (2007), Linguistic Inquiry and Word Count: LIWC2007, the English
dictionary: 4,487 entries in 64 categories. Ireland et al. (2011) computed language style matching
on its nine function-word categories. The copy read here is `LIWC2007_English.dic` from
github.com/illidanlab/subject-harmonization at commit 41836986; the script refuses any file whose
SHA-256 differs.

Usage: build_lexicon_liwc2007.py <LIWC2007_English.dic> <out_dir>
"""
```

   New:

```python
"""Builds the LIWC2007 lexicon of the categories the language measures use."""
```

   The file is then 110 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p scripts/build_lexicon_kobak.py` prints `"""Builds the two Kobak excess-style lexicons from the authors' published data."""`.
- `sed -n 3p scripts/build_lexicon_liwc2007.py` prints `"""Builds the LIWC2007 lexicon of the categories the language measures use."""`.
- `test "$(wc -l < scripts/build_lexicon_kobak.py)" -eq 111 && test "$(wc -l < scripts/build_lexicon_liwc2007.py)" -eq 110` returns 0.
- `sh -c "! grep -qiE 'sprint' scripts/build_lexicon_kobak.py scripts/build_lexicon_liwc2007.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import ast; [ast.parse(open(p).read()) for p in ('scripts/build_lexicon_kobak.py', 'scripts/build_lexicon_liwc2007.py')]"` returns 0.
- `head -1 scripts/build_lexicon_kobak.py scripts/build_lexicon_liwc2007.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check scripts/build_lexicon_kobak.py scripts/build_lexicon_liwc2007.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/build_lexicon_kobak.py scripts/build_lexicon_liwc2007.py`

No test imports either script (`git grep -l build_lexicon_ -- tests research/tests` prints nothing at `76feb96b`), so the `ast.parse` assertion stands for the test command. The scripts are not run: each needs the published input files on the command line. No `mypy` command: `mypy` checks `src/substrate` only.

## observation contract

- No behavior changes; the docstring is not read by either script. No lexicon file is rewritten.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both scripts open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Gap B of the review, entries 51 and 52 of the list in `DECK-chunk-1.md` (deck Settled 9).
- The citations and command-line usage of the old docstrings go with them. The sources stay in the code (`REPO`, `COMMIT`, `COPY`, `SHA256`) and in the `source` and `data` lines each script writes into its lexicon; the arguments are read by `main(argv)`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
