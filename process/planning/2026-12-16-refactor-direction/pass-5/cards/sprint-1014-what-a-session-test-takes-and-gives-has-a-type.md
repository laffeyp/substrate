---
id: 1014
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1014 — what a session test takes and gives has a type

*Committed in substrate-ui.*

## scope

No function in `tests/topologies/session/` takes or gives an `Any`, but for one whose value is any JSON, which says so on its line. These are the places card 971 left for a reader.

## prerequisites

- 425, 448, 450, 453, 501, 504, 517, 565, 566, 574, 576, 604 (the types and the names used here)
- 941–957 (the places of the files)
- 961, 965, 966, 969, 971 (change the files)
- 986 (gives `build_registry` its `Responder`)
- 1011, 1012, 1013

## context_files

- `../standards/python-form.md`, rule 16
- `../sdd-kit-3/AGENTS.md`
- `../substrate/src/substrate_language_models/model_call.py`, `Responder`, `ModelRequest`, `ModelResponse`
- `../substrate/src/substrate_language_models/command_line/stream_parsers.py`, `StreamItem`
- `topologies/session/session_records/context_slice.py`, `ContextSlice`
- `topologies/session/session_tools/run_topology.py`, its Protocols
- the files under "Edits"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only annotations and imports change, but for `_Fails` of `test_run_session.py`, step 3.
- pytest collects the same tests, by name and by case.

## artifact contract

### Files created

- none

### Files modified

- the files under "Edits", all in `tests/topologies/session/`

### Edits

Run from the root of the repository. First, the names and cases of the tests:

```
uv run --project . python -m pytest tests/topologies/session --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-1014.txt"
test -s "${TMPDIR:-/tmp}/tests-before-1014.txt"
```

Each row gives a function, the annotation that is there and the one that takes its place. A name the file does not import yet comes from the home under the table.

1. **A driver and what it answers.**

| File | Function | Old | New |
| --- | --- | --- | --- |
| `test_harness_reasoning_frames.py` | `_ScriptedHarness.respond` | `(self, request: object) -> Any` | `(self, request: ModelRequest) -> ModelResponse` |
| | `_run` | `driver: Any` | `driver: Responder` |
| `test_session_topology_failure_modes.py` | `_build` | `driver: Any` | `driver: Responder` |
| `model_drivers/test_respond_streaming_frames.py` | `_run` | `driver: Any` | `driver: Responder` |
| `model_drivers/test_mcp_channel.py` | `FakeHarness.astream` | `-> Any` | `-> AsyncIterator[StreamItem]` |
| `prompt_assembly/test_system_channel.py` | `_run` | `driver: Any` | `driver: Responder` |
| `prompt_assembly/test_session_compaction_real_model.py` | `_Observed.astream_chat` | `tools: Any = None` | `tools: list[dict[str, object]] \| None = None` |
| | the same | `-> Any` | `-> AsyncIterator[dict[str, object]]` |
| `session_inputs/test_cancel_wait.py` | `Slow.respond` | `(self, request: Any) -> Any` | `(self, request: ModelRequest) -> ModelResponse` |
| `build_and_review_runs/test_run_session.py` | `_run` | `driver: Any` | `driver: Responder` |
| `test_background_notice.py` | `_registry` | `responder: Any` | `responder: DeterministicResponder` |
| `language_analysis/test_language_producer.py`, `test_language_view.py` | `_turn` | `driver: Any` | `driver: Responder` |
| `session_management/session_creation/test_old_tilde_workspace.py` | `spy` | `params: Any = None` | `params: dict[str, Any] \| None = None` |
| | the same | `-> Any` | `-> Responder` |

2. **A session, its manifest and its messages.**

| File | Function | Old | New |
| --- | --- | --- | --- |
| `test_reply_and_return.py` | `_run` | `topo: Any` | `topo: Topology` |
| `child_session_delegation/test_delegate_standing_real_model.py` | `factory` | `manifest: Any` | `manifest: SessionManifest \| None` |
| `session_inputs/test_append_event.py` | `_turn` | `-> Any` | `-> tuple[SessionManifest, Path]` |
| `session_inputs/test_interrupt_pending.py`, `test_running_handles.py` | `_message` | `-> Any` | `-> Callable[[SessionManifest, Path], UserMessage]` |
| `session_management/test_plain_folder.py` | `_create` | `-> Any` | `-> SessionManifest` |
| `session_management/test_background_work.py` | `manifest` | `-> Any` | `-> SimpleNamespace` |
| `session_management/test_session_ending.py` | `Dispatcher.__init__`, `_ending` | `catalog: Any` | `catalog: SessionCatalog` |
| | `Dispatcher.turn_sync` | `resume_event: Any = None` | `resume_event: SessionEndRequested` |
| | `_tree` | `-> Any` | `-> SessionCatalog` |
| `session_management/session_creation/test_session_tool_suite_composition.py` | `capture` | `config: Any` | `config: SessionConfig` |
| | the same | `-> Any` | `-> Callable[[object], None]` |
| `turn_execution/test_run_sequence.py` | `refuse` | `-> Any` | `-> NoReturn` |

3. **`build_and_review_runs/test_run_session.py`**, the class `_Fails`, whole. Its `respond` was no coroutine and took a prompt, so it raised as it was called, and `arespond` was never reached. New:

```python
class _Fails:
    name = "fails"

    async def respond(self, request: ModelRequest) -> ModelResponse:
        raise RuntimeError("the model is down")
```

4. **A script, a tool and what it answers.**

| File | Function | Old | New |
| --- | --- | --- | --- |
| `test_background_notice.py` | `_registry` | `script: Any = None` | `script: list[tuple[str, list[object]]] \| None = None` |
| `build_and_review_runs/test_run_table_ownership.py` | `_start_run` | `script: Any` | `script: list[tuple[str, list[object]]]` |
| `test_session_topology_failure_modes.py` | `_run` in `_boom_tool` | `-> Any` | `-> NoReturn` |
| `build_and_review_runs/test_run_build_review_arguments.py` | `_tuples` | `value: Any` | `value: list[list[Any]]` |
| | its six tests | `result: Any` | `result: tuple[str, Any]` |
| `prompt_assembly/model_skills/test_skill_arguments.py` | `test_skill_pinned` | `result: Any` | `result: tuple[str, Any]` |
| `session_tools/test_substrate_tool_arguments.py` | `_Client.start`, `start_composite` | `inputs: Any` | `inputs: dict[str, Any]` |
| | `_Client.start` | `-> Any` | `-> SimpleNamespace` |
| | `_Client.status` | `-> Any` | `-> RunReport` |
| | `_pair` | `value: Any` | `value: list[Any] \| None` |
| | `_client_calls` | `value: Any` | `value: list[list[Any]]` |
| | `_registry`, and `m` in it | `-> Any` | `-> SimpleNamespace` |
| | `test_a_non_dict_argument_never_reaches_a_body` | `raw: Any` | `raw: str \| int \| list[str]` |

5. **The parts of a prompt, of a record and of a worker.**

| File | Function | Old | New |
| --- | --- | --- | --- |
| `prompt_assembly/test_continued_session_source.py` | `_emitted` | `inp: Any` | `inp: dict[str, list[object]]` |
| `prompt_assembly/test_fragment_source_failure.py` | `_raising` | `-> Any` | `-> NoReturn` |
| `prompt_assembly/test_old_continuation_as_history.py` | `with_old_fragment` | `-> Any` | `-> dict[PromptSource, Callable[[], list[PromptFragment]]]` |
| `language_analysis/test_language_producer.py` | `broken` | `-> Any` | `-> NoReturn` |
| `views/test_turn_state_advance.py` | `_subject` | `payload: Any` | `payload: dict[str, Any]` |
| `model_drivers/test_context_tokens_cache.py` | `_fake_httpx` | `-> Any` | `-> SimpleNamespace` |
| `model_drivers/test_respond_streaming_frames.py` | `image` | `ref: Any` | `ref: BlobRef` |
| `session_inputs/test_cancel_wait.py` | `spying` | `-> Any` | `-> LiveRecord` |
| `session_records/test_delegate_context_slice.py` | `_slice` | `-> Any` | `-> ContextSlice` |
| `turn_execution/test_threads.py` | `run` | see step 6 | |

6. **`turn_execution/test_threads.py`**, the function `run`, whole. New:

```python
def run[Result](
    tmp_path: Path,
    work: Callable[[], Coroutine[Any, Any, Result]],
    handle: TurnHandle | None = None,
    timeout_seconds: float | None = 10.0,
    on_pending_interrupt: Callable[..., object] = lambda *_arguments: None,
) -> Result:
    return threads.run_on_worker(
        lambda _runtime: work(),
        tmp_path / "record",
        verb="resume",
        timeout_seconds=timeout_seconds,
        handle_out=handle or TurnHandle(),
        on_pending_interrupt=on_pending_interrupt,
    )
```

7. **`language_analysis/test_language_producer.py`**, the head of `_mask_instrument`. Old:

```python
def _mask_instrument(value: Any) -> Any:
```

New:

```python
def _mask_instrument(value: Any) -> Any:  # noqa: ANN401 — any JSON value of a record
```

8. The homes of the names:

| Name | Home |
| --- | --- |
| `AsyncIterator`, `Callable`, `Coroutine` | `collections.abc` |
| `NoReturn` | `typing` |
| `SimpleNamespace` | `types` |
| `BlobRef`, `LiveRecord`, `Topology` | `substrate` |
| `ModelRequest`, `ModelResponse`, `Responder` | `substrate_language_models.model_call` |
| `StreamItem` | `substrate_language_models.command_line.stream_parsers` |
| `SessionConfig` | `topologies.session.configuration` |
| `SessionEndRequested` | `topologies.session.events` |
| `SessionCatalog` | `topologies.session.session_management.session_catalog.catalog` |
| `SessionManifest` | `topologies.session.session_management.session_catalog.manifest` |
| `ContextSlice` | `topologies.session.session_records.context_slice` |

9. The imports nothing reads any more, and the format:

```
git diff --name-only -z -- tests | xargs -0 uv run --project . ruff check --select F401 --fix --quiet
git diff --name-only -z -- tests | xargs -0 uv run --project . ruff format
```

### Content assertions

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,F401,F811,F821 tests/topologies/session` returns 0
- `test "$(git grep -c 'noqa: ANN401' -- tests/topologies/session | cut -d: -f2 | paste -sd+ - | bc)" -eq 1`
- The same tests and cases are collected:

```
bash -c 'uv run --project . python -m pytest tests/topologies/session --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-1014.txt" -'
```

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/topologies/session/build_and_review_runs/test_run_session.py tests/topologies/session/turn_execution/test_threads.py tests/topologies/session/session_management/test_session_ending.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The last command runs the three files in which a line that runs, or a default, changes.

## rules

- 16: a type says what the data is. A stand-in has the type of what it stands for.

## done criteria

Ruff finds no `Any` in the head of a function of the session's tests that does not give its reason.

## notes

`npm run build` gives mypy no test, so no type checker reads these annotations. Each was settled by reading what the function does with the value and what its callers give.

In `test_session_ending.py` the stand-in's `resume_event` had a default of `None` that would have failed at `resume_event.source`. `SessionEnding` always gives it.

`_Fails` ends its turn with `model_error` before and after, and the run with the outcome `failed`, which is what its test reads.

A type inside a `dict[str, Any]` or a `list[Any]` stays: the values are the fields of a record or the cells of a committed table, and `ANN401` does not ask for them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One kind of change, annotations: one concept.
