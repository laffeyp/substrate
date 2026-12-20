---
id: 069
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 069 — the length of a page is read in one function

## scope

In `src/substrate_tools/web_tools.py` `web_fetch` reads the page, and `_stated_length` reads what its header says of its length.

## prerequisites

- 061 (moves the module)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_tools/web_tools.py`
- `tests/substrate_tools/test_fetch_and_calculator_arguments.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The scheme check, the 48,000 bytes, the time limit of 20 seconds, the header sent and the marker of a cut page stay.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_tools/web_tools.py`

### Edits

Line numbers are those of the file at `de6c351f`; card 061 changes only the name of the package.

Line 14. Old:

```python
WEB_FETCH_MAX_BYTES = 48000
```

New:

```python
WEB_FETCH_MAX_BYTES = 48_000
_TIMEOUT_SECONDS = 20
```

Lines 21–39. Old:

```python
def web_fetch(a: WebFetch, ctx: ToolContext | None = None) -> str:
    url = str(a.url)
    if urllib.parse.urlsplit(url).scheme not in ("http", "https"):
        raise ValueError(f"web_fetch takes an http(s) URL, not {url!r}")
    req = urllib.request.Request(url, headers={"User-Agent": "substrate-tool-loop"})  # noqa: S310 — scheme checked above
    with urllib.request.urlopen(req, timeout=20) as r:  # noqa: S310 — scheme checked above
        body: str = r.read(WEB_FETCH_MAX_BYTES).decode("utf-8", "replace")
        length = getattr(r, "headers", {}).get("Content-Length") if hasattr(r, "headers") else None
        if length is not None:
            try:
                total = int(length)
            except (TypeError, ValueError):
                total = 0
            if total > WEB_FETCH_MAX_BYTES:
                body += (
                    f"\n… [page is {total} bytes; web_fetch returns the first "
                    f"{WEB_FETCH_MAX_BYTES}]"
                )
        return body
```

New:

```python
def web_fetch(args: WebFetch, ctx: ToolContext | None = None) -> str:
    url = str(args.url)
    if urllib.parse.urlsplit(url).scheme not in ("http", "https"):
        raise ValueError(f"web_fetch takes an http(s) URL, not {url!r}")
    request = urllib.request.Request(url, headers={"User-Agent": "substrate-tool-loop"})  # noqa: S310 — scheme checked above
    with urllib.request.urlopen(request, timeout=_TIMEOUT_SECONDS) as page:  # noqa: S310 — scheme checked above
        text: str = page.read(WEB_FETCH_MAX_BYTES).decode("utf-8", "replace")
        length = _stated_length(page.headers.get("Content-Length"))
    if length <= WEB_FETCH_MAX_BYTES:
        return text
    return f"{text}\n… [page is {length} bytes; web_fetch returns the first {WEB_FETCH_MAX_BYTES}]"


def _stated_length(header: str | None) -> int:
    try:
        return int(header or 0)
    except ValueError:
        return 0
```

### Content assertions

- `sh -c '! grep -nE "getattr|hasattr" src/substrate_tools/web_tools.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_tools/web_tools.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,SIM115 src/substrate_tools/web_tools.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_tools/web_tools.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_tools` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools/test_fetch_and_calculator_arguments.py tests/test_structure.py` returns 0

## observation contract

None; the recorded table `web_fetch_cases` is the check: a page over the cap, a length that is no number, and none.

## rules

- 14: the main path is not nested.
- 19: the error is caught around the one call that raises it. A header that is no number says nothing about the page, as before.

## done criteria

`web_fetch` holds one `with` and no `try`.

## notes

The answer of `urlopen` always has `headers`, so nothing asks whether it does.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
