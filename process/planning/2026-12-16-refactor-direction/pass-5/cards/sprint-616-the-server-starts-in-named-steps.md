---
id: 616
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 616 — the server starts in named steps

*Committed in substrate-ui.*

## scope

`main` in `server.py` calls its steps: the arguments, the claim of the store, the socket, the app, the listeners, the quit. The scan of the store is a function beside it. The address given on the command line is no longer written over the module's defaults.

## prerequisites

- 605 and 614 (change `main`)
- 419, 431 (the imports)

## context_files

- `../standards/python-form.md`, rules 8, 9, 14 and 18
- `../sdd-kit-3/AGENTS.md`
- `server.py`, as card 614 leaves it
- `backend/listeners.py`, `backend/process.py`, `backend/app_state.py`
- `electron/main/daemon_process.ts`, the lines it reads from the server
- `tests/test_server_composition_111.py`, `tests/test_second_daemon_refused.py`, `tests/test_daemon_open_file_limit.py`, `tests/_quit_lock_holder.py`

## signal contract

### Emits

- none — behavior-preserving. `SERVER_STARTED`, `TRACE_OPENED` and `STORE_SCANNED` fire as today, with their payloads.

### Consumes

- the files under `context_files`

### Invariants

- The lines on standard output keep their words and their order: `substrate-ui port=<port>`, the summary, the open-file limit, and later `boot_scan: …`. Electron and the harness read the first and the last.
- `--host` and `--port` keep their defaults and their help. `server.HOST` and `server.PORT` are the defaults of the command line's client.
- The store is claimed before a socket is looked at, and the socket is bound before the TCP port.
- A Unix socket that cannot be bound is told in the summary, and the server goes on.
- `server.App`, `server.AppHTTPServer`, `server.UnixHTTPServer` and `server.raise_open_file_limit` stay names of the module, because the tests reach them there.

## artifact contract

### Files created

- none

### Files modified

- `server.py`
- `scripts/complexity_baseline.json`, one entry

### Edits

1. **`server.py`**, its docstring. Old:

```
Run (from the substrate venv so `substrate` imports):
    cd substrate && uv run python ../substrate-ui/server.py
```

New:

```
Run, from the root of substrate-ui:
    uv run --project . python server.py
```

Its imports. Old:

```python
import atexit
import fcntl
```

New:

```python
import argparse
import atexit
import contextlib
import fcntl
```

Old:

```python
import time
from pathlib import Path
```

New:

```python
import time
from collections import Counter
from pathlib import Path
```

Old:

```python
from topologies.session.session_management.session_catalog.manifest import SessionStatus
```

New:

```python
from topologies.session.session_management.session_catalog.catalog import SessionCatalog
from topologies.session.session_management.session_catalog.manifest import SessionStatus
```

2. **`server.py`**, the function `main`, whole, up to `if __name__ == "__main__":`. New:

```python
def _arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="substrate-ui HTTP server")
    parser.add_argument("--host", default=HOST, help="bind host (default: %(default)s)")
    parser.add_argument(
        "--port", type=int, default=PORT, help="bind port; 0 = ephemeral (default: %(default)s)"
    )
    return parser.parse_args()


def _free_socket_path(store: Path) -> Path:
    default_socket = store / "daemon.sock"
    socket_path = Path(os.environ.get("SUBSTRATE_DAEMON_SOCK", str(default_socket)))
    if socket_path != default_socket:
        _check_socket(store, default_socket, reclaim=False)
    _check_socket(store, socket_path, reclaim=True)
    socket_path.parent.mkdir(parents=True, exist_ok=True)
    return socket_path


def _listen_on_socket(socket_path: Path, app: App) -> tuple[UnixHTTPServer | None, str]:
    try:
        return UnixHTTPServer(str(socket_path), app), f"UDS at {socket_path}"
    except OSError as error:
        length = len(str(socket_path))
        return None, f"UDS unavailable ({error}; {length}-byte path), TCP only"


def _run_boot_scan(catalog: SessionCatalog) -> None:
    started = time.monotonic()
    skipped = catalog.boot_scan()
    manifests = catalog.list_all()
    elapsed = time.monotonic() - started
    statuses = Counter(manifest.status for manifest in manifests)
    note = (
        f"boot_scan: {len(manifests)} manifest(s) in {elapsed:.2f}s — "
        f"{statuses[SessionStatus.PARKED]} parked, "
        f"{statuses[SessionStatus.INTERRUPTED]} interrupted, "
        f"{statuses[SessionStatus.ENDED]} ended"
    )
    if skipped:
        note += f"; SKIPPED {len(skipped)} unparseable manifest(s): {', '.join(skipped[:5])}"
        if len(skipped) > 5:
            note += f" ... (+{len(skipped) - 5} more)"
    print(note, flush=True)
    TRACE.emit(
        Signal.STORE_SCANNED,
        {
            "sessions_found": len(manifests),
            "parked": statuses[SessionStatus.PARKED],
            "interrupted": statuses[SessionStatus.INTERRUPTED],
            "ended": statuses[SessionStatus.ENDED],
            "skipped": len(skipped),
            "duration_ms": int(elapsed * 1000),
        },
    )


def main() -> None:
    open_file_limit = raise_open_file_limit()
    release_python_home()
    install_fault_hooks()
    arguments = _arguments()
    store = substrate_home()
    _claim_store(store)
    socket_path = _free_socket_path(store)
    with contextlib.suppress(OSError):
        WEB.mkdir(exist_ok=True)
    app = App()
    sessions = app.install_registry(
        turn_queue_cap=int(load_daemon_config()["turn_queue_cap"]), auto_boot=False
    )
    app.applications.load()

    socket_server, socket_note = _listen_on_socket(socket_path, app)
    tcp_server = AppHTTPServer((arguments.host, arguments.port), app)
    port = tcp_server.server_address[1]
    print(f"substrate-ui port={port}", flush=True)
    print(
        f"substrate-ui read-API server on http://{arguments.host}:{port}  "
        f"(applications: {', '.join(sorted(app.applications.specs()))}; "
        f"sessions: scanning in background); {socket_note}"
    )
    print(open_file_limit, flush=True)
    TRACE.emit(Signal.SERVER_STARTED, {"port": port})
    TRACE.emit(Signal.TRACE_OPENED, {"process": TraceOpenedProcess.SERVER})
    if socket_server is not None:
        threading.Thread(target=socket_server.serve_forever, daemon=True).start()
    threading.Thread(
        target=_run_boot_scan, args=(sessions.catalog,), daemon=True, name="boot_scan"
    ).start()

    servers = [server for server in (socket_server, tcp_server) if server is not None]
    server_quit = ServerQuit(app.program_stop, servers)
    server_quit.on_sigterm()
    server_quit.on_app_death(socket_path)

    try:
        tcp_server.serve_forever()
    except KeyboardInterrupt:
        if socket_server is not None:
            socket_server.shutdown()
    finally:
        if socket_server is not None:
            socket_path.unlink(missing_ok=True)


```

3. **`scripts/complexity_baseline.json`**. The entry goes:

```json
    {
      "path": "server.py",
      "function": "main",
      "complexity": 11
    },
```

4. `uv run --project . ruff format server.py`

### Content assertions

- `sh -c '! grep -nE "^ *global |^    import " server.py'`
- The defaults are the client's, and a given address does not change them:

```
uv run --project . python -c '
import sys
import server
from command_line import daemon_client
assert (server.HOST, server.PORT) == daemon_client.tcp_host_port()
sys.argv = ["server.py", "--host", "localhost", "--port", "0"]
arguments = server._arguments()
assert (arguments.host, arguments.port) == ("localhost", 0)
assert (server.HOST, server.PORT) == daemon_client.tcp_host_port()
'
```

### Command exit codes

- `uv run --project . ruff check server.py` returns 0
- `uv run --project . ruff format --check server.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,PLW0603,E722,BLE001,S110,SIM115 server.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check server.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `npm run --silent signals` returns 0
- `uv run --project . python server.py --help` returns 0
- `uv run --project . python -m pytest tests/test_server_composition_111.py tests/test_second_daemon_refused.py tests/test_server_long_state_path_106.py tests/test_server_sigterm_109.py tests/test_server_orphan_reaper_515.py tests/test_daemon_open_file_limit.py tests/test_daemon_descriptor_bound.py tests/test_server_uds_transport.py tests/test_quit_stops_runs.py tests/test_substrate_import_boundary.py tests/test_observation_tool.py -q -p no:cacheprovider` returns 0

## observation contract

Ten of the test files start `server.py` as a process, read its port from the first line, and talk to it. `test_server_long_state_path_106.py` gives it a path no socket can have. The packaged app starts it at the close of the pass.

## rules

- 9: `argparse` is imported at the top.
- 14: `main` names the steps, and each does one.
- 18: what the command line gave is handed to the step that needs it, not kept in a global.

## done criteria

`main` reads as the order in which the server starts, and no function changes a module's name.

## notes

The summary was made with the port asked for and then changed to the port bound. It is made once now, after the port is known, with the same words.

The folder of the socket is made a little earlier than it was: before the app, not after it. Nothing reads it in between.

The docstring told of a way to run the server from substrate's folder. The app has an environment of its own, and the runbook starts the server in it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
