---
id: 612
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 612 — a listener is made with its app

*Committed in substrate-ui.*

## scope

In `backend/listeners.py` the class the two listeners share takes the address and the app, and gives both the handler. It took any arguments and passed them on.

## prerequisites

- 601

## context_files

- `../standards/python-form.md`, rules 15 and 16
- `../sdd-kit-3/AGENTS.md`
- `backend/listeners.py`
- `tests/test_daemon_descriptor_bound.py`, `tests/test_daemon_listen_queue.py`
- `vulture_whitelist.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `AppHTTPServer((host, port), app)` and `UnixHTTPServer(socket_path, app)` are made as before, with the backlog `socket.SOMAXCONN`.
- A run of refused accepts prints one line, and the error still reaches `socketserver`.
- The responders learn the bound address of the TCP listener once it is bound.

## artifact contract

### Files created

- none

### Files modified

- `backend/listeners.py`

### Edits

**`backend/listeners.py`**, from the first class to the end. New:

```python
class _NamesRefusedAccepts(socketserver.BaseServer):
    def __init__(self, address: str | tuple[str, int], app: App) -> None:
        self.app = app
        self._is_refusing = False
        super().__init__(address, Handler)

    def get_request(self) -> tuple[Any, Any]:
        try:
            request = super().get_request()
        except OSError as error:
            if error.errno in (errno.EMFILE, errno.ENFILE) and not self._is_refusing:
                self._is_refusing = True
                soft = resource.getrlimit(resource.RLIMIT_NOFILE)[0]
                print(
                    f"accept refused: {errno.errorcode[error.errno]} ({error.strerror}); "
                    f"open-file limit soft {'unlimited' if soft == resource.RLIM_INFINITY else soft}",
                    flush=True,
                )
            raise
        self._is_refusing = False
        return request


class UnixHTTPServer(_NamesRefusedAccepts, socketserver.ThreadingUnixStreamServer):
    daemon_threads = True
    request_queue_size = socket.SOMAXCONN

    def __init__(self, socket_path: str, app: App) -> None:
        super().__init__(socket_path, app)
        self.server_name = "localhost"
        self.server_port = 0


class AppHTTPServer(_NamesRefusedAccepts, ThreadingHTTPServer):
    request_queue_size = socket.SOMAXCONN

    def __init__(self, address: tuple[str, int], app: App) -> None:
        super().__init__(address, app)
        app.responders.set_mcp_address(f"http://127.0.0.1:{self.server_address[1]}")
```

### Content assertions

- `sh -c '! grep -nE "\*args|\*\*kwargs" backend/listeners.py'`

### Command exit codes

- `uv run --project . ruff check backend/listeners.py` returns 0
- `uv run --project . ruff format --check backend/listeners.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,N801,N802,N806 backend/listeners.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/listeners.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_daemon_descriptor_bound.py tests/test_daemon_listen_queue.py tests/test_daemon_open_file_limit.py tests/test_server_uds_transport.py tests/test_server_composition_111.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_daemon_listen_queue.py` sends a burst of connections to both listeners, and `test_daemon_descriptor_bound.py` runs the server out of descriptors and reads its line.

## rules

- 15: a listener is complete once it is made. Its app is set before it is bound, so no request can come before it.
- 16: the arguments have their types.

## done criteria

`ANN401` finds nothing in the module.

## notes

The shared class stands before `TCPServer` in the order Python looks methods up, so its `get_request` is asked first and calls the one of `TCPServer`. The writer typed the three classes over in a small file: mypy takes them, and a TCP listener binds. The stubs give `BaseServer` a `get_request`, and an address of either kind.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, one concept.
