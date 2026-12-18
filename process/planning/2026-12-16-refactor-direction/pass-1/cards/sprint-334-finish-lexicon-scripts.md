# Sprint 334 — finish the two lexicon scripts

---
id: 334
status: pending
phase: 1
pass_kind: architecture
---

## scope

`scripts/build_lexicon_kobak.py` and `scripts/build_lexicon_liwc2007.py` each open with one sentence saying what the script builds, with its usage below and no sprint number.

## prerequisites

- none

## context_files

- `scripts/build_lexicon_kobak.py`
- `scripts/build_lexicon_liwc2007.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the two files above

### Invariants

- No line below either docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `scripts/build_lexicon_kobak.py`
- `scripts/build_lexicon_liwc2007.py`

### Edits

`scripts/build_lexicon_kobak.py`, lines 3–16, old:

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
"""Builds the two Kobak excess-style lexicons from the published yearly counts and annotations.

Usage:
    uv run python scripts/build_lexicon_kobak.py <yearly-counts.csv.gz> <excess_words.csv> <out_dir>

Both inputs come from the `results/` folder of github.com/berenslab/llm-excess-vocab at the commit
in `COMMIT`. `<out_dir>` must exist; the script writes two files there:

- `kobak_style_2024.toml`: the 379 excess style words of 2024;
- `kobak_style_2024_rare.toml`: the 291 of them with a 2024 frequency below 0.02.

It writes neither and exits 1 when the selection does not give 379 and 291 words.
"""
```

`scripts/build_lexicon_liwc2007.py`, lines 3–12, old:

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
"""Builds the LIWC2007 lexicon of the categories the language measures use.

Usage:
    uv run python scripts/build_lexicon_liwc2007.py <LIWC2007_English.dic> <out_dir>

The dictionary comes from the repository and commit in `COPY`; the script exits 1 when its SHA-256
is not the one in `SHA256`. `<out_dir>` must exist; the script writes `liwc2007.toml` there.
"""
```

### Content assertions

- `grep -qxF '"""Builds the two Kobak excess-style lexicons from the published yearly counts and annotations.' scripts/build_lexicon_kobak.py` returns 0
- `grep -qxF '    uv run python scripts/build_lexicon_kobak.py <yearly-counts.csv.gz> <excess_words.csv> <out_dir>' scripts/build_lexicon_kobak.py` returns 0
- `grep -qxF '"""Builds the LIWC2007 lexicon of the categories the language measures use.' scripts/build_lexicon_liwc2007.py` returns 0
- `grep -qxF '    uv run python scripts/build_lexicon_liwc2007.py <LIWC2007_English.dic> <out_dir>' scripts/build_lexicon_liwc2007.py` returns 0
- `sh -c '! grep -qi "sprint" scripts/build_lexicon_kobak.py scripts/build_lexicon_liwc2007.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/build_lexicon_kobak.py scripts/build_lexicon_liwc2007.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/build_lexicon_kobak.py scripts/build_lexicon_liwc2007.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml scripts/build_lexicon_kobak.py scripts/build_lexicon_liwc2007.py` returns 0
- `uv run --locked --extra dev --python 3.12 python -m py_compile scripts/build_lexicon_kobak.py scripts/build_lexicon_liwc2007.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both scripts open with their sentence and compile.

## notes

No test covers either script. The sources stay in the code: `COMMIT`, `REPO` and the `source`, `data` and `construction` lines of `_write` in the Kobak script; `SHA256`, `COPY` and the `source` and `data` lines of `main` in the LIWC script.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
