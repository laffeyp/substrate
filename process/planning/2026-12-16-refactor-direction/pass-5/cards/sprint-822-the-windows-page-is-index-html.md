---
id: 822
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 822 — the window's page is `index.html`

*Committed in substrate-ui.*

## scope

`src/renderer/reveal.html` becomes `src/renderer/index.html`. Vite builds it into `web/dist/index.html`, and the server answers it at `/` and, as before, at `/reveal.html`. Its comments say what the page is and tell no history. What names the old file follows in the same commit.

## prerequisites

- 821 (puts the page in `src/renderer/`)
- 609, 611, 626, 631–633, 636 (change `backend/exchange.py` in other places)
- 607 (changes `tests/test_server.py` in other places)

## context_files

- `../standards/python-form.md`, rules 8, 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "The app" and "What a move takes with it"
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"
- `src/renderer/reveal.html`, `vite.config.ts`
- `backend/exchange.py`, `_CT`, `_static` and `_static_root`
- `tests/test_server.py`, `test_static_index_is_served`
- `.dependency-cruiser.cjs`, the rule `window-only-from-entry`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `/` and `/reveal.html` answer 200 with the page, with a build and without one, and the dev server answers `/reveal.html`.
- The page keeps its title, its Content-Security-Policy, its icon, its one module and `#root`.
- The built script and stylesheet keep their names, `assets/reveal-<hash>.js` and `.css`: the input of the build keeps its key.
- The texts that name `web/reveal.html` "at `d4322e1`" tell of a file of that commit, and stay.

## artifact contract

### Files created

- `src/renderer/index.html`, by `git mv`

### Files modified

- `src/renderer/index.html`, `backend/exchange.py`
- what names the page: `vite.config.ts`, `.dependency-cruiser.cjs`, `src/renderer/window/boot.ts`, `tests/test_server.py`, `README.md`, the runbook, `WORKING_AGREEMENT.md`, two opening texts of the harness

### Edits

Run from the root of the repository, in this order.

1. `git mv src/renderer/reveal.html src/renderer/index.html`

2. **`src/renderer/index.html`**, the whole file:

```html
<!DOCTYPE html>
<!-- SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0 -->
<!-- Copyright (C) 2026 Peter Laffey -->
<!-- The page of every window. Its one module makes the pane registry and draws the window into
     #root. Scripts, styles and images come from the app's own server only. React's style props set
     styles through the DOM, which style-src does not govern, and every stylesheet is a file the
     build emits. connect-src is 'none': it governs fetch, EventSource, WebSocket, XMLHttpRequest
     and sendBeacon, and the page calls none of them. Its requests and streams go to its window host
     over a MessagePort (src/renderer/transport/window_link.ts). The icon is empty, so that no load
     asks for /favicon.ico. -->
<html>
<head>
<meta charset="utf-8">
<link rel="icon" href="data:,">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>substrate · reveal</title>
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'none'">
<script type="module" src="./window/boot.ts"></script>
</head>
<body>
<div id="root"></div>
</body>
</html>
```

3. **`backend/exchange.py`**, two edits. After the table `_CT`. Old:

```python
    ".json": "application/json",
}
```

New:

```python
    ".json": "application/json",
}
_PAGE_ADDRESSES = ("", "/", "/reveal.html")
```

In `_static`. Old:

```python
        if path in ("", "/"):
            self._static_root(WEB, "/reveal.html")
            return
```

New:

```python
        if path in _PAGE_ADDRESSES:
            self._static_root(WEB, "/index.html")
            return
```

4. **`tests/test_server.py`**. After `test_static_index_is_served`, a new test:

```python
def test_the_page_answers_at_both_its_addresses(base: str) -> None:
    with urlopen(base + "/", timeout=10) as root, urlopen(base + "/reveal.html", timeout=10) as old:
        assert old.read() == root.read()
        assert old.headers["Content-Type"] == "text/html"
```

5. What names the page:

```
perl -pi -e 's{src/renderer/reveal\.html}{src/renderer/index.html}g' vite.config.ts README.md RUNBOOK-2026-12-18-project-r13.md harness/library/daemon_client.ts harness/shakeout/health_nav_characterization.ts
perl -pi -e 's{src/renderer/reveal\.html}{src/renderer/index.html}g unless /^\| 20\d\d-/' WORKING_AGREEMENT.md
perl -pi -e 's{src/renderer/reveal(\\*)\.html}{src/renderer/index$1.html}g' .dependency-cruiser.cjs
perl -pi -e 's{"reveal\.html has no #root"}{"index.html has no #root"}' src/renderer/window/boot.ts
```

6. The format:

```
uv run --project ../substrate python ../substrate/scripts/wrap_comments.py harness/library/daemon_client.ts harness/shakeout/health_nav_characterization.ts
npx prettier --write --log-level warn harness/library/daemon_client.ts harness/shakeout/health_nav_characterization.ts src/renderer/window/boot.ts
uv run --project . ruff format backend/exchange.py tests/test_server.py
git add src/renderer/index.html
```

### Content assertions

- `test ! -e src/renderer/reveal.html`
- `sh -c '! git grep -nE "renderer/reveal[\\\\]*\.html|reveal\.html has no" -- . ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `sh -c '! grep -niE "sprint|PLAN-|dc-runtime" src/renderer/index.html'`
- After `npm run build`, the page is built under its new name, with the script under the old one: `sh -c 'test -s web/dist/index.html && test ! -e web/dist/reveal.html && grep -q "/assets/reveal-[^\"]*\.js" web/dist/index.html'`
- The page without a build answers at the same two addresses. The command starts the server's classes on a free port, with the source folder in the place of the built one:

```
uv run --project . python -c '
import threading
from unittest.mock import patch
from urllib.request import urlopen
import server
from backend import exchange, paths
with patch.object(exchange, "WEB", paths._WEB_SRC):
    http = server.AppHTTPServer(("127.0.0.1", 0), None)
    threading.Thread(target=http.serve_forever, daemon=True).start()
    pages = [urlopen(f"http://127.0.0.1:{http.server_address[1]}{address}").read() for address in ("/", "/reveal.html")]
    http.shutdown()
assert pages[0] == pages[1] == (paths._WEB_SRC / "index.html").read_bytes()
'
```

### Command exit codes

- `npm run build` returns 0
- `npm run --silent cycles` returns 0
- `npx prettier --check harness/library/daemon_client.ts harness/shakeout/health_nav_characterization.ts src/renderer/window/boot.ts` returns 0
- `uv run --project . ruff check backend/exchange.py tests/test_server.py` returns 0
- `uv run --project . ruff format --check backend/exchange.py tests/test_server.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/exchange.py tests/test_server.py src/renderer/window/boot.ts` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_server.py tests/test_handler_dispatch.py tests/test_server_security_boundary_110.py -q -p no:cacheprovider` returns 0, after `npm run build`
- `npx tsx harness/run_gates.ts --names csp_holds,electron_security` returns 0, after `npm run build`

## observation contract

`csp_holds` loads the page in the built app, reads its policy, draws its views, and sees every planted connection refused. `electron_security` reads the settings of the live window.

For the close of the pass: `health_nav_characterization`, which polls `/` and compares the page's directives, and `packaged_app_smoke`, which loads `web/dist/index.html` from inside the package.

## rules

- 8: the page's one comment says what it is, with no sprint and no plan.
- 16: the addresses of the page are named once.
- 21: the new test asks the server what a caller asks, at both addresses.

## done criteria

The page has the name the form gives it, and every address that answered with it still does.

## notes

The form fixes the name. `/reveal.html` answered because the server hands out the files of `web/dist` by name. No code of the app asks for it. It stays, because an address the server answers is not taken away by a move.

`/index.html` answered 404 and now answers with the page, because the file bears that name. In the dev server `/` and `/index.html` did not answer and now do; `/reveal.html` goes on answering, because Vite gives the index page for an address that names no file. A probe of two typed pages shows both.

A build made before this card holds `reveal.html` and no `index.html`, so the build runs before the tests.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] The page and the route that answers it: one concept; the rest is what names the page.
