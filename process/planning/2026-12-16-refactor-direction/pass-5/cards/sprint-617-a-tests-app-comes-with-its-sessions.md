---
id: 617
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 617 — a test's app comes with its sessions

*Committed in substrate-ui.*

## scope

The fixture `app` gives an app whose sessions are installed in `tmp_path / "sessions"`. The tests that installed them by hand no longer do. Only tests change.

## prerequisites

- 601, 602 (the paths)
- 613 (changes the tests that read a count)
- 616

## context_files

- `../standards/python-form.md`, rules 12, 15 and 21
- `../sdd-kit-3/AGENTS.md`
- `backend/application_services/owners.py`, `install_registry`
- `tests/conftest.py`
- `tests/orchestration/session/test_session_owners.py`
- `tests/test_server_session_queue_cap.py`, `tests/test_server_session_isolate.py`, `tests/test_session_tasks_endpoints_105.py`, `tests/test_session_registry_boot_scan_preserves_ended.py`
- `tests/test_server_session_create.py`, `tests/test_server_session_delete.py`, `tests/test_server_shutdown_skips_fresh_sessions.py`
- `tests/test_attachment_images_460.py`, `tests/test_turn_attachments_453.py`, `tests/test_quit_queued_turn_699.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test goes, and every assertion asks what it asked. In `test_server_session_create.py` and `test_server_session_delete.py` the path of the store gains its folder `sessions`.
- Each test still has a store of its own.
- A store written before the app reads it is still written first: `test_session_registry_boot_scan_preserves_ended.py` makes its app after it.
- No file outside `tests/` changes.

## artifact contract

### Files created

- none

### Files modified

- by hand: `tests/conftest.py`, `tests/orchestration/session/test_session_owners.py`, `tests/test_server_session_queue_cap.py`, `tests/test_server_session_isolate.py`, `tests/test_session_tasks_endpoints_105.py`, `tests/test_session_registry_boot_scan_preserves_ended.py`
- by the commands, the 81 files that call `app.install_registry(…)` on the fixture's app; `test_server_session_isolate.py` is also changed by hand:
  - `tests/orchestration/`: `applications/test_shipped_manifests.py`, `drivers/test_harness_driver_profiles.py`, `stopping/test_work_refused_while_stopping.py`
  - `tests/`, `test_a…` to `test_h…`: `test_app_cli_folder_115.py`, `test_attachment_images_460.py`, `test_background_tasks_daemon_103.py`, `test_cli_driver_workspace_114.py`, `test_continue_from_494.py`, `test_daemon_control_determinism.py`, `test_daemon_descriptor_bound.py`, `test_daemon_uses_standard_121.py`, `test_damage_inside_a_record.py`, `test_dellm_slash_122.py`, `test_driver_slash_pass_through_123.py`, `test_esc_while_a_long_session_loads.py`, `test_file_bytes_463.py`, `test_file_encodings_462.py`, `test_file_lines_469.py`, `test_file_routes_diff.py`, `test_file_routes_listing.py`, `test_file_routes_watch.py`, `test_file_write_encodings_465.py`, `test_file_written_route.py`, `test_harness_drivers_129.py`
  - `test_l…` to `test_r…`: `test_language_in_child_722.py`, `test_language_route_168.py`, `test_language_shift_route_172.py`, `test_model_class_278_daemon.py`, `test_no_size_limit_471.py`, `test_pair_coding_composite_225c.py`, `test_plain_folder_497.py`, `test_quit_clocks_519.py`, `test_quit_queued_turn_699.py`, `test_reread_language_characterization.py`, `test_reread_tables_characterization.py`, `test_run_routes_182.py`, `test_runs_clear_during_start.py`
  - `test_server_…`: `agent_compat`, `applications_223`, `composition_111`, `daemon_shutdown`, `faults`, `piece_b_review_folds`, `records_bundles`, `security_boundary_110`, `session_410_after_end`, `session_by_name`, `session_create`, `session_create_tools`, `session_delete`, `session_driver_params`, `session_end`, `session_isolate`, `session_list`, `session_patch`, `session_patch_bundle`, `session_patch_guidance_161`, `session_patch_per_turn`, `session_patch_tools`, `session_role`, `session_sse`, `session_tags`, `session_turn`, `session_turn_context`, `shutdown_skips_fresh_sessions`, `signals`, `topology_run_225a`, `topology_status_225d`, `uds_transport`
  - `test_session_…` to `test_w…`: `test_session_composite_cascade_delete_225b.py`, `test_session_composite_cascade_end_225b.py`, `test_session_language_single_flight.py`, `test_session_registry_first_turn_uses_run.py`, `test_session_tool_suite_composition_228.py`, `test_shutdown_interrupts_running_turn_101.py`, `test_turn_attachments_388.py`, `test_turn_attachments_446.py`, `test_turn_attachments_453.py`, `test_workspace_files_348.py`, `test_workspace_watch_349.py`, `test_workspace_write_387.py`

### Edits

1. **`tests/conftest.py`**. Old:

```python
@pytest.fixture
def app() -> object:
    import server

    return server.App()
```

New:

```python
@pytest.fixture
def app(tmp_path: Path) -> "server.App":
    import server

    app = server.App()
    app.install_registry(tmp_path / "sessions")
    return app
```

In the fixture `daemon`, this line goes:

```python
    app.install_registry(tmp_path / "sessions")
```

2. **`tests/orchestration/session/test_session_owners.py`**. Old:

```python
def test_installation_shares_every_owner_and_registers_the_daemon_callbacks(
    app: App, tmp_path: Path
) -> None:
    stop = app.program_stop
```

New:

```python
def test_installation_shares_every_owner_and_registers_the_daemon_callbacks(
    tmp_path: Path,
) -> None:
    app = App()
    stop = app.program_stop
```

In the second test. Old:

```python
    sessions = app.install_registry(base)
```

New:

```python
    sessions = app.sessions
```

3. **`tests/test_server_session_queue_cap.py`**. Old:

```python
@pytest.fixture
def base_cap3(app: server.App, tmp_path: Path) -> str:
    app.install_registry(base=tmp_path, turn_queue_cap=3)
    with serving(app) as base:
```

New:

```python
@pytest.fixture
def app(tmp_path: Path) -> server.App:
    app = server.App()
    app.install_registry(tmp_path / "sessions", turn_queue_cap=3)
    return app


@pytest.fixture
def base_cap3(app: server.App) -> str:
    with serving(app) as base:
```

4. **`tests/test_server_session_isolate.py`**. Old:

```python
    _sb = tmp_path
```

New:

```python
    _sb = app.sessions.base
```

5. **`tests/test_session_tasks_endpoints_105.py`**. These two lines go:

```python
    app.sessions = make_registry(base=tmp_path / "sessions")
    app.background_work.register_end_cleanups(app.sessions.end_callbacks)
```

and this import:

```python
from support.registry_build import make_registry  # noqa: E402
```

6. **`tests/test_session_registry_boot_scan_preserves_ended.py`**. Its two tests write the store and then make an app of their own. Old:

```python
def test_boot_scan_preserves_ended_when_no_record_dir_exists(
    app: server.App, tmp_path: Path
) -> None:
```

New:

```python
def test_boot_scan_preserves_ended_when_no_record_dir_exists(tmp_path: Path) -> None:
```

Old:

```python
def test_boot_scan_preserves_ended_when_record_dir_is_torn(
    app: server.App, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
```

New:

```python
def test_boot_scan_preserves_ended_when_record_dir_is_torn(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
```

In each. Old:

```python
    reg = app.install_registry(base=tmp_path)
```

New:

```python
    reg = server.App().install_registry(base=tmp_path)
```

7. The tests that read the store through `tmp_path`, before the calls go. Run in one shell, with those of 8 and 9:

```
perl -pi -e 's/yield base, tmp_path$/yield base, app.sessions.base/' tests/test_server_agent_compat.py tests/test_server_daemon_shutdown.py tests/test_server_session_create_tools.py tests/test_server_session_isolate.py tests/test_server_session_patch.py tests/test_server_session_patch_per_turn.py tests/test_server_session_role.py tests/test_session_composite_cascade_delete_225b.py tests/test_session_composite_cascade_end_225b.py
perl -pi -e 's/\btmp_path \/ (sid|body\["session_id"\]) \//tmp_path \/ "sessions" \/ $1 \//' tests/test_server_session_create.py tests/test_server_session_delete.py
perl -pi -e 's/^        base=tmp_path,$/        base=app.sessions.base,/' tests/test_server_shutdown_skips_fresh_sessions.py
```

8. The calls. A call whose result is used becomes `app.sessions`; any other goes, and with it the line that made the folder first:

```
OWN_APP=':(exclude)tests/conftest.py :(exclude)tests/_quit_lock_holder.py :(exclude)tests/orchestration/command_line/served_daemon.py :(exclude)tests/orchestration/session/test_session_owners.py :(exclude)tests/test_old_tilde_workspace_159.py :(exclude)tests/test_server_session_queue_cap.py :(exclude)tests/test_session_registry_boot_scan_preserves_ended.py'
CALLERS=$(mktemp)
git grep -lz 'app\.install_registry(' -- tests $(echo $OWN_APP) > "$CALLERS"
xargs -0 perl -ni -e 's/^( *(?:\w+ = |return ))app\.install_registry\(.*\)$/$1app.sessions/; print unless /^ *app\.install_registry\(.*\)$/ || /^ *(?:sb|sessions|state_folders\.sessions_base\(\))\.mkdir\((?:parents=True)?\)$/' < "$CALLERS"
```

9. The argument `tmp_path`, where it was given for that call alone. First the three helpers that hand it on, then every fixture and test whose body no longer names it, then the imports:

```
perl -0777 -pi -e 's/\b_send\(\s*app,\s*tmp_path,\s*/_send(app, /g; s/(def _send\(\s*app: server\.App, )tmp_path: Path, /$1/' tests/test_attachment_images_460.py tests/test_turn_attachments_453.py
perl -pi -e 's/_registry\(tmp_path, app\)/_registry(app)/; s/def _registry\(tmp_path: Path, app/def _registry(app/' tests/test_quit_queued_turn_699.py
xargs -0 perl -0777 -pi -e 's{^((?:\@pytest\.fixture\n)?)(def (\w+)\()((?:(?!\ndef ).)*?)(\) -> [^\n]*:\n)((?:[ \t][^\n]*\n|\n)*)}{my ($mark, $head, $name, $given, $end, $body) = ($1, $2, $3, $4, $5, $6); $given =~ s/,\s*tmp_path: Path\b|\btmp_path: Path,\s*// if ($mark || $name =~ m{^test_}) && $body !~ m{\btmp_path\b}; "$mark$head$given$end$body"}gmse' < "$CALLERS"
xargs -0 uv run --project . ruff check --select F401 --fix < "$CALLERS"
xargs -0 uv run --project . ruff format < "$CALLERS"
rm "$CALLERS"
uv run --project . ruff format tests/conftest.py tests/orchestration/session/test_session_owners.py tests/test_server_session_queue_cap.py tests/test_session_tasks_endpoints_105.py tests/test_session_registry_boot_scan_preserves_ended.py
```

`$(echo $OWN_APP)` gives git one path to each word in `sh` and in `zsh` alike.

### Content assertions

- The calls left are those of an app a file makes for itself:

```
test "$(git grep -l 'install_registry' -- tests | sort | tr '\n' ' ')" = "tests/_quit_lock_holder.py tests/conftest.py tests/orchestration/command_line/served_daemon.py tests/orchestration/session/test_session_owners.py tests/test_old_tilde_workspace_159.py tests/test_server_composition_111.py tests/test_server_session_queue_cap.py tests/test_session_registry_boot_scan_preserves_ended.py "
```

- `test "$(grep -c 'app\.install_registry' tests/test_server_composition_111.py)" -eq 0`
- `sh -c '! git grep -nE "yield base, tmp_path$" -- tests ":(exclude)tests/test_pair_coding_composite_225c.py"'`
- `test -z "$(git diff HEAD --name-only -- . ':(exclude)tests')"`
- No test went:

```
test "$(git grep -hE '^(async )?def test_' HEAD -- tests | wc -l)" -eq "$(git grep -hE '^(async )?def test_' -- tests | wc -l)"
```

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff check --select F821,F841 tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `sh -c 'git grep -lzP "\bapp: (server\.)?App\b|\bdaemon: |\bbusy: |served_daemon" -- "tests/test_*.py" "tests/**/test_*.py" | xargs -0 uv run --project . python -m pytest tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider'` returns 0

## observation contract

None; the card changes no behavior. The last command runs every test that takes the fixture.

## rules

- 12: the store of a test's app is named in one place, not in 81 files.
- 21: a test says what it checks, and the fixture how its app is made.

## done criteria

A test that takes `app` has its sessions, and names no step for them.

## notes

Forty-three files gave `tmp_path` itself as the store, and the rest a folder `sessions` in it. All have the second now but `test_session_registry_boot_scan_preserves_ended.py`, which makes its own app. The files that looked into the store through `tmp_path` ask the app for its folder, or name it.

A test that took `app` and installed nothing has sessions now, in an empty store. Those read: `test_api_record_projection.py`, `test_daemon_listen_queue.py`, `test_end_interrupts_running_turn_107.py`, `test_pty_routes_characterization.py`, `test_server.py`, `test_server_session_interrupt.py`, `test_session_tasks_endpoints_105.py`, `test_workspaces_route.py`, and single tests of `test_work_refused_while_stopping.py`, `test_quit_queued_turn_699.py` and `test_server_composition_111.py`. None asks for an answer that only an app without sessions gives.

`test_end_interrupts_running_turn_107.py` and `test_server_session_interrupt.py` still put sessions with a topology of their own in the app's place. Their store is `tmp_path`, and the scan passes over the folder `sessions` in it, which has no manifest.

`test_work_refused_while_stopping.py` installed its sessions without the scan of the store. Its store is empty, so the scan finds nothing.

Two tests still serve an app without sessions, `test_reread_language_characterization.py` and `test_reread_tables_characterization.py`. They make it themselves, and 618 takes those lines.

The third command of step 9 also takes `tmp_path` from a test that had it and never used it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One fixture and the tests that take it, one concept.
