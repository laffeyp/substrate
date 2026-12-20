---
id: 610
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 610 — each encoding is a row of a table

*Committed in substrate-ui.*

## scope

In `backend/text_forms.py` the Python codec that reads an encoding and the name the trace gives it are looked up in two tables at the top of the module. `line_endings` returns each case by itself.

## prerequisites

- 601
- 462 (changes where `ATTACH_BINARY_SNIFF` is read)

## context_files

- `../standards/python-form.md`, rules 13 and 14
- `../sdd-kit-3/AGENTS.md`
- `backend/text_forms.py`
- `backend/workspace/read.py`, `routes_read.py`, `routes_write.py`, its users
- `tests/test_file_encodings_462.py`, `tests/test_file_write_encodings_465.py`

## signal contract

### Emits

- none — behavior-preserving. `FILE_READ.encoding` and `FILE_WRITTEN.encoding` keep their values.

### Consumes

- the files under `context_files`

### Invariants

- The seven public names stay, with what they take and give.
- A file in UTF-16 is written back with the byte order it had, and a new one little-endian with its mark.

## artifact contract

### Files created

- none

### Files modified

- `backend/text_forms.py`

### Edits

Below the imports, the functions `line_endings`, `written_encoding` and `decode_as`, and `WRITE_CODECS` between them, are written anew. Old:

```python
def line_endings(text: str) -> str | None:
    crlf = text.count("\r\n")
    lf = text.count("\n") - crlf
    if not crlf and not lf:
        return None
    return "mixed" if crlf and lf else "crlf" if crlf else "lf"


WRITE_CODECS = ("utf-8", "utf-8-bom", "utf-16", "latin-1")


def written_encoding(encoding: str, data: bytes) -> FileWrittenEncoding:
    if encoding == "latin-1":
        return (
            FileWrittenEncoding.BYTES
            if b"\x00" in data[:ATTACH_BINARY_SNIFF]
            else FileWrittenEncoding.LATIN1
        )
    return {
        "utf-8": FileWrittenEncoding.UTF8,
        "utf-8-bom": FileWrittenEncoding.UTF8_BOM,
        "utf-16": FileWrittenEncoding.UTF16,
    }[encoding]


def decode_as(data: bytes, encoding: str) -> str:
    if encoding == "utf-8-bom":
        return data.decode("utf-8-sig")
    if encoding == "utf-16":
        return data.decode("utf-16")
    return data.decode(encoding)
```

New:

```python
WRITE_CODECS = ("utf-8", "utf-8-bom", "utf-16", "latin-1")

_PYTHON_CODECS = {"utf-8-bom": "utf-8-sig"}

_WRITTEN_ENCODINGS = {
    "utf-8": FileWrittenEncoding.UTF8,
    "utf-8-bom": FileWrittenEncoding.UTF8_BOM,
    "utf-16": FileWrittenEncoding.UTF16,
    "latin-1": FileWrittenEncoding.LATIN1,
}


def line_endings(text: str) -> str | None:
    crlf = text.count("\r\n")
    lf = text.count("\n") - crlf
    if crlf and lf:
        return "mixed"
    if crlf:
        return "crlf"
    return "lf" if lf else None


def written_encoding(encoding: str, data: bytes) -> FileWrittenEncoding:
    if encoding == "latin-1" and b"\x00" in data[:ATTACH_BINARY_SNIFF]:
        return FileWrittenEncoding.BYTES
    return _WRITTEN_ENCODINGS[encoding]


def decode_as(data: bytes, encoding: str) -> str:
    return data.decode(_PYTHON_CODECS.get(encoding, encoding))
```

### Content assertions

- Every case gives what it gave:

```
uv run --project . python -c '
from backend import text_forms as forms
assert [forms.line_endings(text) for text in ("", "a", "a\n", "a\r\n", "a\r\nb\n")] == [None, None, "lf", "crlf", "mixed"]
for encoding in forms.WRITE_CODECS:
    assert forms.decode_as(forms.encode_as("é\n", encoding, b""), encoding) == "é\n", encoding
assert forms.encode_as("a", "utf-16", b"\xfe\xff\x00b") == b"\xfe\xff\x00a"
assert [str(forms.written_encoding(encoding, b"a")) for encoding in forms.WRITE_CODECS] == ["utf8", "utf8_bom", "utf16", "latin1"]
assert str(forms.written_encoding("latin-1", b"\x00")) == "bytes"
'
```

### Command exit codes

- `uv run --project . ruff check backend/text_forms.py` returns 0
- `uv run --project . ruff format --check backend/text_forms.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 backend/text_forms.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/text_forms.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . python -m pytest tests/test_file_encodings_462.py tests/test_file_write_encodings_465.py tests/test_file_routes_read.py tests/test_file_routes_write.py tests/test_file_lines_469.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The tests read and save files in each encoding through a served backend, and read the tags.

## rules

- 13: the same question of the encoding is a table, where it was a chain of tests.
- 14: each function returns its special case first.

## done criteria

No function of the module asks for an encoding by name but for what that encoding alone does.

## notes

The names of the encodings stay strings. The page sends and reads them as JSON, and `routes_write.py` refuses one that is not in `WRITE_CODECS` with the list of them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module, one concept.
