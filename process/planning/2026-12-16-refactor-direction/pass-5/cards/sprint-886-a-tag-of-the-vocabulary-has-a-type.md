---
id: 886
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 886 — a tag of the vocabulary has a type

*Committed in substrate-ui.*

## scope

`gen_signals.py` reads the locked vocabulary once into types, a `Vocabulary` of `Tag`s with their `Field`s, and renders each part of a generated file in a function of its own. The three files it generates do not change by a byte.

## prerequisites

- 691, 821, 851

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/generate/gen_signals.py`, as card 851 leaves it
- `src/renderer/vocabulary/signals/versions/current.json`, one tag and `temporal_invariants`
- `tests/test_signals_generated.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `src/renderer/vocabulary/signals.gen.ts`, `src/shared/signals.gen.ts` and `signals_gen.py` are the same, byte for byte.
- The script runs under a plain `python3`, with the standard library alone.
- Its lines, `--check` and its exit codes stay. `outputs` keeps its name, which the test uses.

## artifact contract

### Files created

- none

### Files modified

- `scripts/generate/gen_signals.py`

### Edits

1. Its docstring, whole. New:

```python
"""Generate the names and payload types of the signal vocabulary for TypeScript and Python.

The tag names and enum values are written in src/renderer/vocabulary/signals/versions/current.json
and nowhere else; the code names them through these files:

  src/renderer/vocabulary/signals.gen.ts and src/shared/signals.gen.ts
      `Signal`, one string enum for each enum field, `SignalPayloads` (each tag's payload type) and
      `TEMPORAL_WITHIN_MS` (each timing rule's window)
  signals_gen.py
      `Signal` and one StrEnum for each enum field

Usage, from the root of the repository:
  python3 scripts/generate/gen_signals.py          # write the files
  python3 scripts/generate/gen_signals.py --check  # exit 1 if any is stale
"""
```

2. The imports. Old:

```python
import sys
from pathlib import Path
```

New:

```python
import sys
from pathlib import Path
from typing import NamedTuple
```

3. From `def pascal` to the end of the file, whole. New:

```python
TYPESCRIPT_TYPES = {
    "int": "number",
    "float": "number",
    "string": "string",
    "bool": "boolean",
    "object": "Record<string, unknown>",
    "list": "unknown[]",
}


class FieldType(NamedTuple):
    base: str
    values: list[str]
    is_nullable: bool


class Field(NamedTuple):
    name: str
    type: FieldType
    is_optional: bool


class Tag(NamedTuple):
    name: str
    is_retired: bool
    types: dict[str, FieldType]
    fields: list[Field]


class Vocabulary(NamedTuple):
    version: str
    tags: list[Tag]
    windows: dict[str, int]

    @property
    def live_tags(self) -> list[Tag]:
        return [tag for tag in self.tags if not tag.is_retired]


def parse_type(written: str) -> FieldType:
    text = re.sub(r"\s*\([^)]*\)", "", written).strip()
    is_nullable = text.endswith(" or null")
    text = text.removesuffix(" or null").strip()
    if text.startswith("enum "):
        values = [value.strip() for value in text.removeprefix("enum ").split("|")]
        return FieldType("enum", values, is_nullable)
    return FieldType("list" if text.startswith("list") else text, [], is_nullable)


def parse_tag(raw: dict) -> Tag:
    types = {name: parse_type(written) for name, written in raw.get("field_types", {}).items()}
    optional = raw.get("optional_payload", [])
    fields = [
        Field(name, types.get(name, parse_type("object")), is_optional=name in optional)
        for name in (*raw["payload"], *optional)
    ]
    return Tag(raw["name"], bool(raw.get("retired")), types, fields)


def load_vocabulary() -> Vocabulary:
    raw = json.loads(VOCAB.read_text())
    rules = raw["temporal_invariants"]["invariants"]
    return Vocabulary(
        version=raw["vocabulary_version"],
        tags=[parse_tag(tag) for tag in raw["tags"]],
        windows={rule["id"]: rule["within_ms"] for rule in rules},
    )


def pascal(name: str) -> str:
    return "".join(word.capitalize() for word in name.split("_"))


def enums(vocabulary: Vocabulary) -> dict[str, list[str]]:
    return {
        pascal(tag.name) + pascal(name): field_type.values
        for tag in vocabulary.tags
        for name, field_type in tag.types.items()
        if field_type.base == "enum"
    }


def typescript_enum(name: str, members: dict[str, str]) -> list[str]:
    lines = [f"  {member} = {json.dumps(value)}," for member, value in members.items()]
    return [f"export enum {name} {{", *lines, "}", ""]


def typescript_field(tag: Tag, field: Field) -> str:
    is_enum = field.type.base == "enum"
    base = pascal(tag.name) + pascal(field.name) if is_enum else TYPESCRIPT_TYPES[field.type.base]
    optional = "?" if field.is_optional else ""
    nullable = " | null" if field.type.is_nullable else ""
    return f"{field.name}{optional}: {base}{nullable}"


def typescript_payload(tag: Tag) -> str:
    if not tag.fields:
        return f"  [Signal.{tag.name}]: Record<string, never>;"
    fields = "; ".join(typescript_field(tag, field) for field in tag.fields)
    return f"  [Signal.{tag.name}]: {{ {fields} }};"


def render_typescript(vocabulary: Vocabulary) -> str:
    windows = ", ".join(f"{rule}: {window}" for rule, window in vocabulary.windows.items())
    lines = [
        *(f"// {line}" for line in (*HEADER.splitlines(), *NOTE.splitlines())),
        "",
        f"export const VOCAB_VERSION = {json.dumps(vocabulary.version)};",
        "",
        "/** Each temporal rule's window in ms, by its id in temporal_invariants. */",
        f"export const TEMPORAL_WITHIN_MS = {{ {windows} }} as const;",
        "",
        *typescript_enum("Signal", {tag.name: tag.name for tag in vocabulary.live_tags}),
    ]
    for name, values in enums(vocabulary).items():
        lines += typescript_enum(name, {value.upper(): value for value in values})
    payloads = [typescript_payload(tag) for tag in vocabulary.live_tags]
    lines += ["export interface SignalPayloads {", *payloads, "}", ""]
    return "\n".join(lines)


def python_enum(name: str, members: dict[str, str]) -> list[str]:
    lines = [f"    {member} = {json.dumps(value)}" for member, value in members.items()]
    return ["", "", f"class {name}(StrEnum):", *lines]


def render_python(vocabulary: Vocabulary) -> str:
    lines = [
        *(f"# {line}" for line in HEADER.splitlines()),
        f'"""{NOTE}"""',
        "",
        "from enum import StrEnum",
        "",
        f"VOCAB_VERSION = {json.dumps(vocabulary.version)}",
        *python_enum("Signal", {tag.name: tag.name for tag in vocabulary.live_tags}),
    ]
    for name, values in enums(vocabulary).items():
        lines += python_enum(name, {value.upper(): value for value in values})
    return "\n".join([*lines, ""])


def outputs() -> dict[Path, str]:
    vocabulary = load_vocabulary()
    typescript = render_typescript(vocabulary)
    return {**dict.fromkeys(TS_OUTS, typescript), PY_OUT: render_python(vocabulary)}


def report_stale(texts: dict[Path, str]) -> int:
    stale = [path for path, text in texts.items() if not path.exists() or path.read_text() != text]
    for path in stale:
        sys.stderr.write(
            f"gen_signals: {path} is stale; run python3 scripts/generate/gen_signals.py\n"
        )
    return 1 if stale else 0


def main(arguments: list[str]) -> int:
    texts = outputs()
    if "--check" in arguments:
        return report_stale(texts)
    for path, text in texts.items():
        path.write_text(text)
        print(f"gen_signals: wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
```

The constants above it, `ROOT`, `VOCAB`, `TS_OUTS`, `PY_OUT`, `HEADER` and `NOTE`, stay as card 851 leaves them.

4. The format:

```
uv run --project . ruff format scripts/generate/gen_signals.py
```

### Content assertions

- `sh -c '! grep -nE "[Ss]print" scripts/generate/gen_signals.py'`
- The generator writes what is committed, under a plain `python3`: `sh -c 'python3 scripts/generate/gen_signals.py && git diff --exit-code -- src signals_gen.py'`
- No two enum fields bear one name, so none is lost in the table of enums:

```
PYTHONPATH=scripts/generate python3 -c '
import gen_signals
vocabulary = gen_signals.load_vocabulary()
fields = [name for tag in vocabulary.tags for name, found in tag.types.items() if found.base == "enum"]
assert len(fields) == len(gen_signals.enums(vocabulary))
'
```

- The old generator and the new one give the same text for a vocabulary with the cases the committed one may lack: a tag with no field, a nullable and optional enum, a field with no type, a retired tag. They say the same of a stale file:

```
bash -c '
set -eu
kept=$(mktemp -d)
git show HEAD:scripts/generate/gen_signals.py > "$kept/before.py"
printf "%s" "{\"vocabulary_version\": \"9.9\", \"temporal_invariants\": {\"invariants\": [{\"id\": \"T1\", \"within_ms\": 5}]}, \"tags\": [{\"name\": \"NOTHING_SAID\", \"payload\": []}, {\"name\": \"PANE_CUT\", \"payload\": [\"how\", \"untyped\"], \"optional_payload\": [\"why\", \"rows\"], \"field_types\": {\"how\": \"enum left | right_side (a side)\", \"why\": \"enum key | menu or null\", \"rows\": \"list of int or null\"}}, {\"name\": \"OLD_ONE\", \"retired\": true, \"payload\": [\"mode\"], \"field_types\": {\"mode\": \"enum a | b\"}}]}" > "$kept/vocabulary.json"
PYTHONPATH="scripts/generate:$kept" python3 - "$kept/vocabulary.json" <<"PY"
import sys
from pathlib import Path

import before
import gen_signals

path = Path(sys.argv[1])
before.VOCAB = gen_signals.VOCAB = path
old, new = before.load(), gen_signals.load_vocabulary()
note = gen_signals.NOTE
assert before.NOTE == note
assert before.render_ts(old) == gen_signals.render_typescript(new)
assert before.render_py(old) == gen_signals.render_python(new)
PY
trap "git checkout HEAD -- signals_gen.py" EXIT
printf "x" >> signals_gen.py
cp "$kept/before.py" scripts/generate/before.py
for name in before gen_signals; do (set +e; python3 "scripts/generate/$name.py" --check; echo "exit $?") > "$kept/$name.out" 2>&1; done
rm scripts/generate/before.py
cmp "$kept/before.out" "$kept/gen_signals.out"; grep -q "exit 1" "$kept/gen_signals.out"
'
```

### Command exit codes

- `uv run --project . ruff check scripts/generate` returns 0
- `uv run --project . ruff format --check scripts/generate` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/generate/gen_signals.py` returns 0
- `python3 scripts/generate/gen_signals.py --check` returns 0
- `npm run --silent signals` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_signals_generated.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The second assertion writes the files and finds no difference.

## rules

- 8: the description says what the script makes.
- 16: a tag was a `dict` whose keys every function had to know; it is read once, where it enters, into a type.
- 14 and 18: rendering takes a `Vocabulary` and returns text; `main` reads and writes.

## done criteria

The three generated files are unchanged, and the old generator and the new one agree on the made-up vocabulary.

## notes

The types are `NamedTuple`s and not msgspec Structs, because the script is run with a plain `python3`, which need not hold msgspec.

`pascal` gives the same word: the old one put the name in small letters and then raised the first of each word, which is what `str.capitalize` does.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
