---
id: 303
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 303 — the categories of LIWC are read in one place

## scope

`scripts/build_lexicon_liwc2007.py` reads the dictionary's text into its categories with one function, makes the lexicon's text with another, and leaves the files to `main`. The lexicon is the same byte for byte.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/build_lexicon_liwc2007.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- For the same dictionary, `liwc2007.toml` is the same bytes and the line printed is the same.
- A dictionary with another SHA-256 is refused with the same message and exit code 1.
- The two arguments stay, in their order.

## artifact contract

### Files created

- none

### Files modified

- `scripts/build_lexicon_liwc2007.py`

### Edits

The first 56 lines, to the end of `LSM`, stay as they are. What follows, from `def read(` to the end of the file, becomes:

```python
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
```

Last, the format: `uv run --locked --extra dev --python 3.12 ruff format scripts/build_lexicon_liwc2007.py`.

### Content assertions

- A dictionary of two categories and an entry in both is read:

```
uv run --locked --extra dev --python 3.12 python -c '
from scripts.build_lexicon_liwc2007 import words_by_category
text = "%\n1\tfunct\n2\tnegate\n%\nNot\t1\t2\nthe\t1\nno*\t2\t\n"
assert words_by_category(text) == {"funct": {"not", "the"}, "negate": {"not", "no*"}}
'
```

- `sh -c '! uv run --locked --extra dev --python 3.12 python scripts/build_lexicon_liwc2007.py LICENSE /tmp 2>/dev/null'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/build_lexicon_liwc2007.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/build_lexicon_liwc2007.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: `json.dumps` writes the list of the nine categories, where a `join` of quoted names did.
- 14: reading the dictionary, making the text and writing the file are three jobs.
- 16: a category is a set of words; each reader made it one.
- 17: `q`, `c`, `src` and `out` are gone.
- 18: the two middle functions take and return values.

## done criteria

The dictionary's form is known in `words_by_category` alone, and the lexicon's in `_lexicon` alone.

## notes

`NOTES` held a typographic apostrophe that a `replace` turned into the plain one; it holds the plain one. A blank line among the entries was passed over by a test of its own; `line.split("\t")` gives such a line no numbers, so it still adds nothing.

The lexicon is in substrate-ui and names this script in `built_by`, so its name and place stay. The dictionary is in neither repository.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
