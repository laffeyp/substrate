# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Builds the LIWC2007 lexicon of the categories the language measures use.

Usage:
    uv run python scripts/build_lexicon_liwc2007.py <LIWC2007_English.dic> <out_dir>

The dictionary comes from the repository and commit in `COPY`; the script exits 1 when its SHA-256
is not the one in `SHA256`. `<out_dir>` must exist; the script writes `liwc2007.toml` there.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

SHA256 = "e586afedd2bc4cab9960b45dbacfab0c2c5329cd70824968efa0911db049c535"
COPY = "github.com/illidanlab/subject-harmonization at 418369867f80a6c006988928cb3be623011a2e0d"
WANTED = {
    "funct": "function_words",
    "ppron": "personal_pronouns",
    "ipron": "impersonal_pronouns",
    "article": "articles",
    "conj": "conjunctions",
    "preps": "prepositions",
    "auxverb": "auxiliary_verbs",
    "adverb": "high_frequency_adverbs",
    "negate": "negations",
    "quant": "quantifiers",
    "i": "first_singular",
    "we": "first_plural",
    "you": "second_person",
    "shehe": "third_singular",
    "they": "third_plural",
    "tentat": "tentative",
    "certain": "certainty",
    "posemo": "positive_emotion",
    "swear": "swear_words",
    "assent": "assent",
    "nonfl": "nonfluencies",
    "filler": "fillers",
}
LSM = [
    "personal_pronouns",
    "impersonal_pronouns",
    "articles",
    "conjunctions",
    "prepositions",
    "auxiliary_verbs",
    "high_frequency_adverbs",
    "negations",
    "quantifiers",
]


DESCRIPTION = "LIWC2007 categories: function words and the nine language-style-matching categories, persons, tentative and certainty words, positive emotion, and informal markers."
SOURCE = "Pennebaker, Booth & Francis (2007), LIWC2007, English dictionary (4,487 entries, 64 categories); categories used for LSM: Ireland, Slatcher, Eastwick, Scissors, Finkel & Pennebaker (2011), Psychological Science 22(1), 39-44, Table 1"
LICENCE = "LIWC2007 dictionary, Pennebaker Conglomerates; entries used as published"
CONSTRUCTION = "Each category is copied from the dictionary entry by entry, case-folded, with the LIWC category names mapped to the names here (funct -> function_words, preps -> prepositions, adverb -> high_frequency_adverbs, ...). A word may sit in several categories, as in LIWC."
NOTES = "An entry ending in * matches every token that starts with the part before it (LIWC convention). LIWC lists some contractions both with and without the apostrophe (dont, don't); both are kept."
FORMULA = "per category: 1 - |p1 - p2| / (p1 + p2 + 0.0001), p = the category percentage of all word tokens; LSM = the mean over the nine categories"


def words_by_category(dictionary: str) -> dict[str, set[str]]:
    _, header, body = dictionary.split("%", 2)
    names = {}
    for line in header.strip().splitlines():
        number, name = line.split("\t")
        names[number.strip()] = name.strip()
    words: dict[str, set[str]] = {name: set() for name in names.values()}
    for line in body.strip().splitlines():
        word, *numbers = line.split("\t")
        for number in numbers:
            if number.strip():
                words[names[number.strip()]].add(word.strip().casefold())
    return words


def _lexicon(words: dict[str, set[str]]) -> str:
    lines = [
        "[lexicon]",
        'name = "liwc2007"',
        "version = 1",
        'preprocessing = "substrate-text-1"',
        'kind = "word-categories"',
        f"description = {json.dumps(DESCRIPTION)}",
        f"source = {json.dumps(SOURCE)}",
        f"data = {json.dumps(f'LIWC2007_English.dic, {COPY}, SHA-256 {SHA256}')}",
        f"licence = {json.dumps(LICENCE)}",
        'built_by = "scripts/build_lexicon_liwc2007.py"',
        f"construction = {json.dumps(CONSTRUCTION)}",
        'wildcard = "*"',
        f"notes = {json.dumps(NOTES)}",
        "",
        "[lsm]",
        f"categories = {json.dumps(LSM)}",
        f"formula = {json.dumps(FORMULA)}",
        'source = "Ireland et al. (2011), p. 40"',
        "",
        "[categories]",
    ]
    for category, name in WANTED.items():
        entries = [f"  {json.dumps(word)}," for word in sorted(words[category])]
        lines += [f"{name} = [", *entries, "]"]
    return "\n".join(lines) + "\n"


def main(arguments: list[str]) -> int:
    dictionary, folder = Path(arguments[1]), Path(arguments[2])
    held = dictionary.read_bytes()
    digest = hashlib.sha256(held).hexdigest()
    if digest != SHA256:
        print(f"{dictionary}: SHA-256 {digest}, expected {SHA256}", file=sys.stderr)
        return 1
    text = held.decode("latin-1").replace("\r\n", "\n").replace("\r", "\n")
    words = words_by_category(text)
    (folder / "liwc2007.toml").write_text(_lexicon(words), encoding="utf-8")
    counted = (f"{name} {len(words[category])}" for category, name in WANTED.items())
    print("liwc2007: " + ", ".join(counted))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
