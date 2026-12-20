---
id: 556
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 556 — a text is read line by line

*Committed in substrate-ui.*

## scope

`topologies/session/language_analysis/text_measurement/text.py`: `parse`, one function of complexity 31 with five functions inside it, becomes `_BlockReader`, which takes one line at a time and has one method for each form of line. The scans of `_Inline` that looked for a pair of backticks or a run of underscores by hand are two patterns. Every text splits into the tokens, sentences and counts it did.

## prerequisites

- 555 (pins the split of 1,262 texts)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/language_analysis/text_measurement/text.py`
- `docs/language/substrate-text-1.md`, the rules the module carries out
- `tests/language/test_language_measures_304.py`, `test_tokenizer_reproduces_the_fixture`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `parse`, `words`, `Token`, `TokenKind`, `FormatCounts`, `Parsed`, `PREPROCESSING` and `ABBREVIATIONS` keep their names and their types.
- The characters of `_FOLD` are not typed again: two of them are spaces that look like the plain one.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/language_analysis/text_measurement/text.py`
- `scripts/complexity_baseline.json`, one entry goes
- `scripts/dead_code_baseline.json`, two entries come

### Edits

1. **`text.py`**, its docstring. Old:

```python
"""substrate-text-1: the split of one text into tokens, sentences and format counts.

The rules are docs/language/substrate-text-1.md; each comment names the rule it implements. The
expected output for every rule is tests/fixtures/language/substrate-text-1.json.
"""
```

New:

```python
"""substrate-text-1: the split of one text into tokens, sentences and format counts.

The rules are in docs/language/substrate-text-1.md, and the output each one asks for is in
tests/fixtures/language/substrate-text-1.json.
"""
```

2. After the line of `_BOLD`, two patterns. Old:

```python
_BOLD = re.compile(r"\*\*(?=\S)(.+?)(?<=\S)\*\*|__(?=\S)(.+?)(?<=\S)__")
```

New:

```python
_BOLD = re.compile(r"\*\*(?=\S)(.+?)(?<=\S)\*\*|__(?=\S)(.+?)(?<=\S)__")
_CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)", re.DOTALL)
_UNDERSCORES = re.compile(r"_+")
```

3. Everything from `class _Inline:` (line 94) to the end of `parse` (line 342) goes. New, in its place, between `_is_word_char` and `words`, which both stay:

```python
def _joins_a_word(text: str, at: int) -> bool:
    if at + 1 >= len(text) or not _is_word_char(text[at + 1]):
        return False
    mark = text[at]
    return mark in "'-." or (mark == "," and text[at - 1].isdigit() and text[at + 1].isdigit())


def _word_end(text: str, start: int) -> int:
    end = start + 1
    while end < len(text):
        if _is_word_char(text[end]):
            end += 1
        elif _joins_a_word(text, end):
            end += 2
        else:
            break
    return end


class _Inline:
    def __init__(self, counts: FormatCounts) -> None:
        self._counts = counts
        self._held: list[Token] = []

    def prepare(self, raw: str) -> str:
        text = _CODE_SPAN.sub(self._hold_code, raw)
        text = _LINK.sub(lambda link: link.group(1), text)
        text = _AUTOLINK.sub(lambda link: self._hold_url(link.group(1)), text)
        text = _URL.sub(self._hold_bare_url, text)
        text = _EMAIL.sub(lambda email: self._hold(Token(email.group(), TokenKind.EMAIL)), text)
        text = self._without_emphasis(text)
        self._counts.em_dashes += text.count("—")
        self._counts.exclamations += text.count("!")
        return text.translate(_FOLD)

    def tokens(self, prepared: str) -> list[Token]:
        found: list[Token] = []
        at = 0
        while at < len(prepared):
            place = ord(prepared[at]) - _PUA_BASE
            end = at + 1
            if 0 <= place < len(self._held):
                found.append(self._held[place])
            elif _is_word_char(prepared[at]):
                end = _word_end(prepared, at)
                found.append(Token(prepared[at:end].casefold(), TokenKind.WORD))
            at = end
        return found

    def sentences(self, prepared: str) -> list[list[Token]]:
        found: list[list[Token]] = []
        start = 0
        for terminal in _TERMINAL.finditer(prepared):
            if self._is_after_an_abbreviation(prepared[start : terminal.start()], terminal):
                continue
            if "?" in terminal.group(1):
                self._counts.questions += 1
            found.append(self.tokens(prepared[start : terminal.end()]))
            start = terminal.end()
        found.append(self.tokens(prepared[start:]))
        return [sentence for sentence in found if sentence]

    def _is_after_an_abbreviation(self, before: str, terminal: re.Match[str]) -> bool:
        if terminal.group(1) != "." or not before or not _is_word_char(before[-1]):
            return False
        last = self.tokens(before.rsplit(None, 1)[-1])[-1]
        if last.kind is not TokenKind.WORD:
            return False
        return last.text in ABBREVIATIONS or (len(last.text) == 1 and last.text.isalpha())

    def _hold(self, token: Token) -> str:
        self._held.append(token)
        return chr(_PUA_BASE + len(self._held) - 1)

    def _hold_code(self, span: re.Match[str]) -> str:
        self._counts.code_spans += 1
        return self._hold(Token(f"`{span.group(2).strip()}`", TokenKind.CODE))

    def _hold_url(self, url: str) -> str:
        self._counts.urls += 1
        return self._hold(Token(url, TokenKind.URL))

    def _hold_bare_url(self, found: re.Match[str]) -> str:
        url = found.group().rstrip(_URL_TAIL)
        return self._hold_url(url) + found.group()[len(url) :]

    def _without_emphasis(self, text: str) -> str:
        self._counts.bold_spans += len(_BOLD.findall(text))
        text = text.replace("*", "").replace("~~", "")

        def inside_a_word(run: re.Match[str]) -> str:
            before = text[run.start() - 1] if run.start() > 0 else " "
            after = text[run.end()] if run.end() < len(text) else " "
            return run.group() if _is_word_char(before) and _is_word_char(after) else ""

        return _UNDERSCORES.sub(inside_a_word, text)


class _BlockReader:
    def __init__(self) -> None:
        self._counts = FormatCounts()
        self._inline = _Inline(self._counts)
        self._tokens: list[Token] = []
        self._sentences: list[tuple[Token, ...]] = []
        self._units: list[tuple[Token, ...]] = []
        self._kind = _Block.NONE
        self._lines: list[str] = []
        self._closing_fence: re.Pattern[str] | None = None
        self._forms: tuple[tuple[re.Pattern[str], Callable[[re.Match[str]], None]], ...] = (
            (_FENCE, self._open_fence),
            (_HEADING, self._take_heading),
            (_TABLE, self._take_table_row),
            (_BREAK, self._take_break),
            (_ITEM, self._take_item),
            (_QUOTE, self._take_quote),
        )

    def read(self, line: str) -> None:
        if self._closing_fence is not None:
            if self._closing_fence.match(line):
                self._closing_fence = None
            return
        if not line.strip():
            self._end_block()
            return
        for form, take in self._forms:
            found = form.match(line)
            if found is not None:
                take(found)
                return
        self._take_prose(line)

    def parsed(self) -> Parsed:
        self._end_block()
        return Parsed(
            tuple(self._tokens), tuple(self._sentences), tuple(self._units), self._counts
        )

    def _open_fence(self, fence: re.Match[str]) -> None:
        self._end_block()
        self._counts.code_blocks += 1
        marks = fence.group(1)
        self._closing_fence = re.compile(
            rf"^ {{0,3}}{re.escape(marks[0])}{{{len(marks)},}}[ \t]*$"
        )

    def _take_heading(self, heading: re.Match[str]) -> None:
        self._end_block()
        self._counts.headings += 1
        self._add_unit(_CLOSING_HASHES.sub("", heading.group(2) or ""))

    def _take_table_row(self, row: re.Match[str]) -> None:
        self._end_block()
        line = row.string
        if _DELIMITER_ROW.match(line):
            return
        self._counts.table_rows += 1
        for cell in line.strip().strip("|").split("|"):
            self._add_unit(cell)

    def _take_break(self, _rule: re.Match[str]) -> None:
        self._end_block()

    def _take_item(self, item: re.Match[str]) -> None:
        self._start_block(_Block.ITEM, item.group(1))
        self._counts.list_items += 1

    def _take_quote(self, quote: re.Match[str]) -> None:
        if self._kind is _Block.QUOTE:
            self._lines.append(quote.group(1))
            return
        self._start_block(_Block.QUOTE, quote.group(1))
        self._counts.block_quotes += 1

    def _take_prose(self, line: str) -> None:
        if self._kind is not _Block.NONE:
            self._lines.append(line)
            return
        self._start_block(_Block.PARAGRAPH, line)
        self._counts.paragraphs += 1

    def _start_block(self, kind: _Block, first_line: str) -> None:
        self._end_block()
        self._kind, self._lines = kind, [first_line]

    def _end_block(self) -> None:
        segment: list[str] = []
        for line in self._lines:
            ends_hard = line.endswith(("  ", "\\"))
            segment.append(line.rstrip(" \\") if ends_hard else line.strip())
            if ends_hard:
                self._add_sentences(" ".join(segment))
                segment = []
        if segment:
            self._add_sentences(" ".join(segment))
        self._kind, self._lines = _Block.NONE, []

    def _add_unit(self, raw: str) -> None:
        unit = tuple(self._inline.tokens(self._inline.prepare(raw)))
        if unit:
            self._tokens.extend(unit)
            self._units.append(unit)

    def _add_sentences(self, raw: str) -> None:
        for sentence in map(tuple, self._inline.sentences(self._inline.prepare(raw))):
            self._tokens.extend(sentence)
            self._units.append(sentence)
            self._sentences.append(sentence)


def parse(text: str) -> Parsed:
    reader = _BlockReader()
    unified = unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n")
    for line in unified.split("\n"):
        reader.read(line)
    return reader.parsed()
```

4. Its imports. Old:

```python
import re
import unicodedata
from dataclasses import dataclass, field
```

New:

```python
import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, field
```

5. `uv run --project . ruff format topologies/session/language_analysis/text_measurement/text.py`, then **`scripts/complexity_baseline.json`**: `uv run --project . python scripts/check_complexity.py --prune`. The entry of `parse` goes, and no other.

6. **`scripts/dead_code_baseline.json`**, two entries, each after the one for `code_blocks` of the same kind. `format_rates` reads this field by its name in a string, as it reads the others; until now a method of the same name hid it from vulture:

```json
    {
      "file": "topologies/session/language_analysis/text_measurement/text.py",
      "kind": "unused attribute",
      "symbol": "code_spans",
      "note": "read by name in measures.format_rates"
    },
```

```json
    {
      "file": "topologies/session/language_analysis/text_measurement/text.py",
      "kind": "unused variable",
      "symbol": "code_spans",
      "note": "read by name in measures.format_rates"
    },
```

### Content assertions

- `sh -c '! grep -n "text_measurement/text.py" scripts/complexity_baseline.json'`
- `sh -c '! grep -n "nonlocal" topologies/session/language_analysis/text_measurement/text.py'`
- `sh -c 'test "$(git diff HEAD -- scripts/complexity_baseline.json | grep -c "^-  ")" -eq 5'`

### Command exit codes

- `uv run --project . ruff check topologies/session/language_analysis/text_measurement/text.py` returns 0
- `uv run --project . ruff format --check topologies/session/language_analysis/text_measurement/text.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001 topologies/session/language_analysis/text_measurement/text.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/language_analysis/text_measurement/text.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/language tests/orchestration/language tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_each_committed_text_splits_into_the_tokens_it_did` compares 1,262 texts, and the fixture gives the output of each rule.

## rules

- 12: `re` finds a run and its pair; the module no longer scans for them.
- 13: the forms of a line are a table of a pattern and what takes it.
- 14: each method takes one form of line, and the boolean that told a sentence from another unit is gone.
- 15: what five inner functions shared through `nonlocal` is the state of one class.

## done criteria

No function of the module is over the complexity limit, and every pinned text splits as it did.

## notes

The order of the table is the order of the tests it replaces: a break of three dashes is asked for before a list item.

The writer compared the two patterns with the scans they replace, over the 1,262 texts and 200,000 strings of random backticks, underscores and stars: no result, held token or count differed.

A sentence ends at whitespace or at the end, so the text before a terminal is never empty when the terminal follows a word; `before` is asked first all the same, as the old code asked `m.start() > 0`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its baseline, one concept.
