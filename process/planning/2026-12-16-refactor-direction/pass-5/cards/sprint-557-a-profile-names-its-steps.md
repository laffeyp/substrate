---
id: 557
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 557 — a profile names its steps

*Committed in substrate-ui.*

## scope

`profile` in `topologies/session/language_analysis/text_measurement/profile.py` calls a step for each thing it did in one body: the words counted against the lexicons, the measures of the vocabulary, all the measures, and the instrument. Every measure has its key, its place and its value.

## prerequisites

- 555 (pins every measure and partial of 1,262 texts)
- 556

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/language_analysis/text_measurement/profile.py`
- `topologies/session/language_analysis/text_measurement/measures.py`, `lexicon.py`
- `tests/language/test_language_windows_306.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The keys of `measures` and of `partials["lexicon"]` keep their order: a `LanguageProfile` is written with them.
- `Params`, `Instrument` and `Profile` do not change, so the digest of the instrument does not.
- A measure below its minimum is `None`, and its key stays.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/language_analysis/text_measurement/profile.py`
- `scripts/baselines/names.json`, one number

### Edits

1. **`profile.py`**, its docstring. Old:

```python
"""Every one-text measure of a text, with the parameters, preprocessing and lexicon versions it
was computed under (: a stored value names everything needed to recompute it)."""
```

New:

```python
"""Every measure of one text, with the parameters, the preprocessing and the versions of the word
lists it was computed under, so that a stored value names all that computing it again needs."""
```

2. Its imports. Old:

```python
from collections import Counter
from dataclasses import asdict, dataclass
```

New:

```python
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
```

3. The function `profile`, from line 145 to the end of the file. New:

```python
def _prefixed(
    prefix: str, values: Mapping[str, float | None]
) -> dict[str, float | None]:
    return {f"{prefix}_{name}": value for name, value in values.items()}


def _unless_below(
    minimum: int, size: int, values: dict[str, float | None]
) -> dict[str, float | None]:
    return values if size >= minimum else dict.fromkeys(values)


def _lexicon_counts(
    parsed: Parsed, runs: list[list[str]], frequencies: Counter[str], edge: int
) -> dict[str, int]:
    opening = _padding_index().count(word_runs(parsed.sentences[:edge]))
    closing = _padding_index().count(word_runs(parsed.sentences[-edge:]))
    return {
        **_index().count(runs),
        CONTRACTIONS: sum(count for word, count in frequencies.items() if is_contraction(word)),
        **{f"{name}_opening": opening[name] for name in OPENING},
        **{f"{name}_closing": closing[name] for name in CLOSING},
    }


def _vocabulary_measures(
    text_words: Sequence[str], settings: Params
) -> dict[str, float | None]:
    count = len(text_words)
    zipf = m.zipf(text_words, settings.zipf_xmin)
    heaps = m.heaps(text_words, settings.heaps_points, settings.heaps_start)
    return {
        "ttr": m.ttr(text_words),
        "mattr": m.mattr(text_words, settings.mattr_window),
        "mtld": (
            m.mtld(text_words, settings.mtld_threshold) if count >= m.MIN_WORDS_MTLD else None
        ),
        "hdd": m.hdd(text_words, settings.hdd_draws),
        **_prefixed("zipf", _unless_below(m.MIN_WORDS_ZIPF, count, zipf)),
        **_prefixed("heaps", _unless_below(m.MIN_WORDS_HEAPS, count, heaps)),
        "entropy": m.entropy(text_words) if count >= m.MIN_WORDS_ENTROPY else None,
    }


def _instrument(settings: Params) -> Instrument:
    return Instrument(
        params=asdict(settings),
        minimums=dict(m.MINIMUMS),
        lexicons=provenance(lexicon_names()),
        compressor=f"zlib {zlib.ZLIB_VERSION}",
    )


def profile(text: str, params: Params | None = None, parsed: Parsed | None = None) -> Profile:
    settings = params or Params()
    split = parsed or parse(text)
    text_words = words(split)
    count = len(text_words)
    runs = word_runs(split.units)
    frequencies = Counter(text_words)
    lexicon = _lexicon_counts(split, runs, frequencies, settings.padding_edge_sentences)
    lengths = [
        sum(1 for token in sentence if token.kind is TokenKind.WORD)
        for sentence in split.sentences
    ]
    long_enough = len(lengths) >= m.MIN_SENTENCES_DFA
    burstiness = m.burstiness(text_words, settings.burst_min_occurrences)
    return Profile(
        library=LIBRARY_VERSION,
        preprocessing=PREPROCESSING,
        instrument=_instrument(settings),
        measures={
            "tokens": len(split.tokens),
            "words": count,
            "sentences": len(split.sentences),
            "paragraphs": split.format.paragraphs,
            **_prefixed("sentence_length", m.rhythm(lengths)),
            **_vocabulary_measures(text_words, settings),
            "compression_ratio": m.compression_ratio(text, settings.zlib_level),
            "repeated_ngram_rate": m.repeated_ngram_rate(runs, settings.ngram),
            **_prefixed("burstiness", burstiness),
            "dfa_alpha": m.dfa([float(length) for length in lengths]) if long_enough else None,
            **_prefixed("format", m.format_rates(split.format, count)),
            **m.readability(text_words, len(split.sentences)),
            **{
                f"rate_{name}": 1000 * found / count if count else None
                for name, found in lexicon.items()
            },
        },
        partials={
            "freq": dict(frequencies),
            "sentence_lengths": lengths,
            "lexicon": lexicon,
            "format": asdict(split.format),
        },
    )
```

4. `uv run --project . ruff format topologies/session/language_analysis/text_measurement/profile.py`

5. **`scripts/baselines/names.json`**. Old:

```json
  "substrate-ui/topologies/session/language_analysis/text_measurement/profile.py": 5,
```

New:

```json
  "substrate-ui/topologies/session/language_analysis/text_measurement/profile.py": 3,
```

### Content assertions

- `sh -c 'test "$(git diff HEAD --name-only | wc -l)" -eq 2'`

### Command exit codes

- `uv run --project . ruff check topologies/session/language_analysis/text_measurement/profile.py` returns 0
- `uv run --project . ruff format --check topologies/session/language_analysis/text_measurement/profile.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/language_analysis/text_measurement/profile.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/language_analysis/text_measurement/profile.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/language tests/orchestration/language -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_each_committed_text_has_the_profile_it_had` reads every value and the order of the keys.

## rules

- 14: `profile` names its steps, and each does one of them.
- 17: `ws`, `doc` and `n` say what they are.

## done criteria

The digest of the profiles is the one of card 555.

## notes

`Params` is the name a caller and three tests use, and `params` is a key of the instrument whose digest stands in old records, so both stay; they are the three names the baseline still holds.

The module `measures` is bound as `m`, as its tests bind it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its baseline, one concept.
