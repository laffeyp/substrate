---
id: 972
status: pending
phase: 5
pass_kind: docs
---

# Sprint 972 — a test file says what it checks

*Committed in substrate-ui.*

## scope

Every file under `tests/` opens with a description that says what it checks or holds, and tells no history: no sprint, stage, card, decision number, review, date or account of how the code was before.

## prerequisites

- 941–957 (the names and places of the files)
- 963, 965, 967–971 (change other lines of the files)

## context_files

- `../standards/python-form.md`, rule 8
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments" and "Tone canon"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the description at the top of a file changes.
- A description that an earlier card of this pass wrote, and that tells no history, stays.

## artifact contract

### Files created

- none

### Files modified

- by the program: the 246 files its table names

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The descriptions. The program is run once and not kept. A line of the table gives the name of a file, which is unique under `tests/`, and its text. The program lays the text out at 100 columns:

```
uv run --project . python - <<'PY'
import ast
import subprocess
import textwrap
from pathlib import Path

TEXTS = """
conftest.py | Gives each run of the tests its own state root, home and trace folder, set before anything of the app is imported, and gives each test the server's module state as it found it.
file_routes.py | Calls the routes of one session of a served app, and reads what the server traced for them.
language_stand_in.py | A stand-in for the command of the language child: it records its process id, does what the test asks, and then runs the real child.
reread.py | A session with background commands, two delegated children and a build, and the reading of its record.
serving.py | Serves one app on a free port for a test, and calls its routes.
session_build.py | Builds a `SessionConfig` with the settings most tests share, so that a test names only what it varies.
text.py | Text of a given length whose words vary, so that it counts as many tokens as a prompt of that length.
model_call_stubs.py | Responders that answer one text or fail, and the events a Producer's body gives.
session_turns.py | Runs one turn of a session on a driver that keeps every prompt, and reads the record.
tool_argument_calls.py | Reads the arguments a tool call records, and what the tool answers to them.
fake_cli.py | A stand-in for the sign-in command of a command-line driver, run in the server's terminal. Its one argument chooses what it does: `echo` reads a line and prints it back, `exit3` fails, `wait` waits to be killed, `flood` prints more than the server's buffer holds, and `env` prints the value of `NO_OPEN_BROWSER`. Every write is flushed at once.
workspace_builder.py | Writes the workspaces the tests of the file routes read: a git repository that holds every shape a route meets and one change since its commit, a plain folder, a folder of repositories, and a repository with no commit. Every modified time is fixed.
session_ci_topology.py | A session whose turns a script sends: the driver stepper fires the next message on each `Returned`, and the last turn, `/exit`, finalises the run.
test_scripted_session_declaration.py | Checks that the scripted session declares its driver stepper, the first message and the Trigger that fires the next one.
test_measure_catalog.py | Checks that every measure of a profile has an entry in the catalog.
test_language_drift.py | Checks the Page-Hinkley detector against river's `PageHinkley`, in both directions, and on series whose answer is known.
test_language_measures.py | Checks the tokenizer on its fixtures and the lexicon's entries, each measure against a value worked out by hand, and those with a published implementation against it.
test_language_windows.py | Checks that a measure is reported only for a window at least as long as its minimum.
test_lexicons.py | Checks that every lexicon names its source and licence, and that every entry is written as the tokenizer gives it.
test_profile_instrument.py | Checks that the digest of the instrument belongs to the profile.
test_application_manifests.py | Checks how the manifests of a folder are read: none, a valid one, and a malformed one, passed over or refused.
test_shipped_manifests.py | Checks that each shipped manifest is read, that the inputs it asks for are the arguments its topology takes, and that the list keeps its order.
test_background_bash_real_model.py | A live model starts a server in the background, reads its log, fetches a page and stops it. A small model does not always take the four steps in order, so one of three tries must take them all, and every call in every try must get a right result. Substrate's `test_background_server.py` holds the same four steps with scripted calls.
test_background_notice.py | Checks that the model hears when a background task ends: once, at its next step, with the task's outcome.
test_background_notice_real_model.py | A live model names the output of a background command it was told not to read, which it can know only from the notice that the command ended.
test_session_end_stops_tasks.py | Checks that the end of a session stops its background tasks.
test_task_table_owner.py | Checks that the tools of a session and the cleanup at its end hold one `TaskTable`, so that a task the session starts stops when the session ends.
test_old_style_fragments.py | Checks that a record with style fragments, written before styles had the system channel, still gives its prompt.
test_bundles.py | Checks how a bundle is loaded, how a chain of `extends` is composed, and the bytes of the text it gives.
test_guidance_levels.py | Checks the default guidance level of each class of model, and that each level is a bundle.
test_shipped_bundles.py | Checks that every shipped bundle loads.
test_standard_bundle.py | Pins what a session on each shipped bundle puts before the conversation: the system part, the head and the reminder line. After an intended change of a text, `SUBSTRATE_UPDATE_GOLDEN=1` writes the golden files again, and their diff shows each head that changed.
test_template_interpolation.py | Checks how the wizard fills the blanks of a template.
test_delegate_arguments.py | Checks that `delegate` reads each argument from the recorded list as it is, and that the model's schema and the record keep their forms.
test_delegate_child_session.py | Checks that every delegated child is a session of its own: its model, workspace, bundle, tools and parent, its turn to its own step limit, and its answer as the tool's result.
test_delegate_context_slice.py | Checks that `delegate` puts a slice of the caller's record before the child's task, cut at 8 KiB between events.
test_delegate_reaches_an_ended_or_vanished_session.py | Checks what a named session does when a delegate reaches it: an ended one resumes, a deleted one and one never registered are refused, and without a topology no turn runs.
test_delegate_schema.py | Checks that the schema of `delegate` names every argument it takes, refuses any other, and reaches a model with its mark for arguments handed on whole.
test_delegate_standing_real_model.py | A live model delegates to a named session, which answers on its own record and remembers the first call on the second. The caller's model decides to name the session, so a run can fail for no fault of the code; `test_delegate_via_standing_session.py` proves the wiring with scripted calls.
test_delegate_to_named_session.py | Checks that `delegate` with a session's name runs the task as a turn of that session.
test_delegate_via_standing_session.py | Checks that a delegated task runs as the next turn of a named session, and that two callers of one session take turns without mixing their writes.
test_cli_reasoning_argv.py | Checks that a reasoning level reaches the arguments each command-line driver is started with. A fake executable records them.
test_command_line_context_tokens.py | Checks that the context window of a command-line driver is read from the user's `config.toml`, with a default when it names none.
test_context_tokens_cache.py | Checks how the window of an Ollama model is read from `/api/show`, whatever its family, and that the answer is kept for its time.
test_context_tokens_lookup_real_model.py | Checks that the window read for a local model is the one the live Ollama gives for its tag, and that a second read within its time asks nothing. It is skipped without Ollama or the model.
test_context_window.py | Checks where the window of a command-line driver comes from, in order: the driver's live report, its own settings, the maker's window for the model, the user's `config.toml`, the default. `SessionStarted` names the source.
test_driver_effort_and_cache.py | Checks that a change of a driver's parameters builds its Responder again, and that the reasoning effort reaches its command or its request.
test_harness_driver_profiles.py | Checks that a command-line driver runs with its own setup switched off, its own tools on and full permission in its workspace, and that nothing the app ships holds an attribution to a model or an e-mail address.
test_harness_driver_streams.py | Checks that each command-line driver names the format of its stream, the flags that ask for it, and how it takes a tool server.
test_model_classes.py | Checks the class of each model: a command-line driver, or a small, medium or large one by its parameters.
test_ollama_reasoning_request.py | Checks that the reasoning setting reaches the request to Ollama.
test_language_intents.py | Checks that the catalog names the measures of a relation, and that the table of intents reads from the texts of length and tone.
test_language_lines.py | Checks the measures of every text of a scripted session against values counted by hand.
test_language_producer.py | Checks that the language Producer measures each turn between its final reply and its `Returned`.
test_language_view.py | Checks the language view of a record with a change of length and a jump in its replies.
test_language_vocabulary.py | Checks the events and constants of the language measures.
test_mcp_channel.py | Checks that a command-line driver calls the session's tools over the tool server: the call and its result are recorded as the session's own, the waiting request gets the result, and no second model step starts.
test_changes_reach_next_prompt.py | Checks that a change made between two messages is in the prompt of the second.
test_compaction_clearing.py | Checks that compaction clears old tool output before it drops a turn, so that requests and replies outlast a turn of heavy reading.
test_compaction_real_drivers.py | Checks, on every family of driver, that a model answers from a fact of an early turn after a heavy read has forced a cut. It runs with `SUBSTRATE_LIVE_DRIVER_TESTS=1`.
test_compaction_vocabulary.py | Checks that a `TranscriptCompacted` of an older record still reads, and that the new fields go out and come back.
test_continued_as_history.py | Checks that a continued conversation is the session's earliest history: its turns are numbered from below zero, no Trigger acts on them, and compaction ages them out.
test_continued_session_source.py | Checks that a continued conversation is written as events after the opening fragments, and that the source older records name for it still reads.
test_environment_baseline.py | Checks that the environment a session opens in is recorded once, and goes to the model on the system channel.
test_fragment_source_failure.py | Checks that an opening source that fails is recorded as a warning with its name and its error, that the others still give their fragments, and that the session goes on.
test_guidance_mid_session.py | Checks that a change of guidance takes its bundle with it, and that the history names the levels.
test_guidance_texts_are_generic.py | Checks that no shipped guidance names a model, a vendor, a person or a tool, or speaks as "I".
test_harness_prompt_measured.py | Checks that the prompt of a command-line driver is counted by what its first model call reports.
test_history_by_reference.py | Checks that a model step records the range of its history and not a copy of it, and that the prompt built from the range is the one built from the whole record.
test_length_tone_controls.py | Checks that each position of length and tone but the default writes one fragment on the system channel, and that a change writes it again.
test_length_tone_real_model.py | Asks a live model one question under each position of length and tone, prints the replies for a reader, and checks that a terse one is shorter than a full one. It runs with `SUBSTRATE_LIVE_DRIVER_TESTS=1`.
test_memory.py | Checks memory: the indexes of the user's folder and of the repository's load as one fragment, cut at a limit, a topic is read when asked for, and a save is a file write on the record.
test_old_continuation_as_history.py | Checks that a conversation an older record holds as one fragment is planned as the session's oldest history, and ages out with it.
test_prompt_built_once.py | Checks that the model gets one prompt for each call, in its order, and that the record holds the same text.
test_prompt_composition_real_model.py | Checks on a live model that each source of the prompt reaches it, by a word only that source holds.
test_prompt_fragment_bundle.py | Checks the fragments of a bundle: each methodology of its chain in order, the style of the caller over its parents, and none without a bundle.
test_prompt_fragment_parent_context.py | Checks the fragment that holds a slice of a parent's record: its text, where it came from, what was left out, and the filter by kind.
test_prompt_fragment_role.py | Checks the fragment of a role: its text and file, none without a role, and a failed Producer for a role that does not exist.
test_prompt_fragment_tools_suite.py | Checks the fragment that lists a session's tools, and its place in the prompt.
test_prompt_window.py | Checks the window of a prompt's history: nothing is dropped when it fits, the oldest turns go first and in one range, and the current turn stays.
test_reminder_line_and_session_changed.py | Checks that the reminder line stands after the current message at every step, and that a change of driver, bundle, reminder or date is recorded and told to the model.
test_role_prompt_resolver.py | Checks where the prompt of a role is looked up, layer by layer.
test_seed_alone_exceeds.py | Checks that a session whose seed alone passes its share of the window writes one warning at its opening, and no other session does.
test_session_compaction_real_model.py | A live model with a window of 2,048 tokens talks until its history no longer fits: each cut is recorded, every later turn gets a reply, no model step fails, and every prompt fits by the session's count and by Ollama's own.
test_session_open_fragments.py | Checks that every opening fragment reaches the prompt, each methodology of a chain among them, and that a resume writes none again.
test_system_channel.py | Checks that a bundle's style goes on the system channel of a driver that has one and ahead of the prompt of any other, and that the record holds what the driver read.
test_token_scale.py | Checks that Claude's tokens are counted with its tokenizer and a measured factor, for the history and for the head.
test_tool_outputs_sent_once.py | Checks that each tool output reaches the model once in a turn.
test_transcript_final_once.py | Checks that a plain reply reaches the next prompt once, and that a final answer that differs from it is there too.
test_boot_scan_concurrent.py | Checks that a request made while the store is scanned is not overwritten by the older copy the scan has read.
test_boot_scan_restart.py | Checks that a second start reads every session from the store and sets its status by its record: interrupted, ended or parked.
test_by_name.py | Checks that a session is found by its name, by the instance that made it and by one started later on the same store.
test_interrupt_pending.py | Checks that an interrupt a turn cannot take yet is kept, answered as pending, and carried out once the turn's loop is free.
test_lazy_turn_index.py | Checks that the scan of the store reads no record for its turns, and that a session's index is worked out once, when it is first asked for.
test_name_collision.py | Checks that a second session cannot take a name, and that a hundred created at once keep their ids, their names and the index whole.
test_session_rules.py | Checks the rules of the sessions together: an ended one takes a turn again, a driver's version is kept, turns are numbered when asked for, and the seed opens every prompt.
test_sessions.py | Checks what the sessions offer on their store, with no server: creation, lookup, status, the lock of a turn and the queue.
test_turn_lock_timeout.py | Checks that a turn can wait for its session's lock a bounded time, and then says that the session is busy.
test_append_event.py | Checks that an event from outside is recorded once: in a live run through its Producer, at rest by itself.
test_running_handles.py | Checks that an interrupt reaches a delegated child's run through the handle found by the child's record, on the child's own loop.
test_attachments.py | Checks that a message records what is attached to it, that the prompt holds each text under the message, and that a message with none is as before.
test_handoff_control.py | Checks the handoff setting: the text of each position, what is refused, a change in a session, and the count of topology calls for each turn.
test_harness_calls_recorded.py | Checks that the tool calls a command-line driver makes itself are recorded with their results.
test_harness_reasoning_frames.py | Checks that the reasoning a command-line driver streams is recorded apart from its reply.
test_harness_tool_calls.py | Checks that the tool calls of a command-line driver are events of the turn, start no Producer, and stand in the history between the message and the reply.
test_interrupt_during_bootstrap.py | Checks that an interrupt sent while a turn is starting ends that turn.
test_interrupt_end_to_end.py | Checks an interrupt through the whole session: sent through its input Producer while a tool runs, it is recorded, gives one fragment, and is in the next model step's prompt and in no later turn's.
test_kind_names.py | Checks that each kind of event is named for its class, and that each set of kinds names every one of its classes.
test_model_thinking.py | Checks that a model's thinking is recorded before its reply, in pieces with their offsets, and that no prompt ever holds it.
test_native_streaming_frames.py | Checks the pieces a model with its own tool calls streams into the record.
test_parked_session_resumes.py | Checks that a session parked by an earlier version of the code resumes: its committed record, copied, takes a second turn.
test_record_shapes_both_read.py | Checks that the older and the newer way of recording a turn give the same transcript and the same replies.
test_reply_and_return.py | Checks that each model call writes one `ModelReply`, that every turn ends with `Returned` and its reason, and what each reason stands for.
test_reply_usage_real_model.py | Checks on a live model that each reply carries the counts of tokens Ollama gave.
test_respond_streaming_frames.py | Checks the pieces a driver streams into the record: their order, their offsets and their end, with and without tools.
test_session_continued.py | Checks that a session records the conversation it continues as its earliest turns, and that one that continues none is as any other.
test_session_declared.py | Checks that the session is a Topology of typed parts, and that the names of its Producers, Triggers and Views are those the records hold.
test_session_errors_name_the_value.py | Checks that no error of the session shows a value by its `repr` where the text names it.
test_session_producers.py | Checks that one Producer gives every opening source of a prompt, what the opening of a session writes, and that a resume writes no second first message.
test_session_record_turns.py | Checks that the turns read from a record hold each final reply, every reply and the model's thinking, and that their type is never recorded.
test_session_scripted_record.py | Checks that the scripted session finalises with its turns in order, and that a fresh run matches the committed record.
test_session_started_instrument.py | Checks that a session records one `SessionStarted`, with every field set.
test_session_topology_failure_modes.py | Checks how a session goes on after a model error, after an interrupt and at its limit of turns.
test_session_topology_refuses_all_completed.py | Checks that a session refuses the policy `all_completed`, alone or inside others, because a paused run could never resume under it.
test_session_topology_scripted_turns.py | Checks a session turn by turn with a scripted model: two tool calls and a reply, a resumed second turn, and the end at `/exit`.
test_session_topology_three_turns.py | Checks a session of two turns and an exit, resumed between its pauses as the server does, and in one run as the scripted session does: its events in order, what each holds, its Producers and Triggers, and a replay that matches.
test_session_vocabulary_constants.py | Checks the words of the session's constants, and that each set of kinds and Trigger names is whole.
test_settings_change.py | Checks that a setting changed between two turns is recorded with its old and new value, against a committed stream of events, and that the comparison finds a planted change.
test_termination_set_once.py | Checks that a session states its termination once.
test_trigger_names.py | Checks that every Trigger of a session is named for what it starts and the event it answers.
test_turn_failure_state.py | Checks what a failed turn leaves: the session parked, its turns counted, and its record ended in words.
test_turn_returns_once_under_streaming_guard.py | Checks that a turn that streams its reply returns once.
test_turn_state_advance.py | Checks the states of a turn: folded over the committed records they agree with what each Trigger asks for, and a table holds every step from one to the next.
test_run_build_review_arguments.py | Checks how the run, build and review tools read the arguments a model gives, right and wrong, against a table of what each records, answers and calls.
test_skill_arguments.py | Checks how the skill tool reads the arguments a model gives, right and wrong, against a table of what each records and answers.
test_run_session.py | Checks a run session: the topology writes its first message, and when its turn ends it reports and finalises.
test_run_table_ownership.py | Checks that one `RunTable` serves a session's run tool, its model step, the server's list and the cleanup at its end, so that a run is listed, reported once, and stopped with the session.
test_run_vocabulary.py | Checks the events and constants of the runs a session starts.
test_tools_say_what_comes_next.py | Checks that the tools that start work tell the model what comes next.
test_dellm.py | Checks that the `dellm` skill loads only when asked for: by the user's slash command before the model starts, or by the model through the skill tool.
test_plain_folder.py | Checks that a session can leave its workspace a plain folder, and that without that wish the folder becomes a repository.
test_workspace.py | Checks that every workspace is a git repository, and that a worktree is made from it.
test_api_record_projection.py | Checks that each projection of a record the server gives equals the one worked out from the whole record, and that only those that read payloads open its blobs.
test_app_cli_folder.py | Checks that the command-line roles of an application run in the run's own folder: a reviewer in its worktree, the others in a folder made for the run and removed after it. The driver is a stand-in that prints where it runs.
test_attachment_images.py | Checks that a file that begins as a JPEG, PNG, GIF or WebP goes to the model as an image, that any other binary file does not, and that a text file named as an image goes as text.
test_attachment_marks.py | Checks that the words the server opens a reference line with are those the page looks for.
test_background_task_tools.py | Checks that a session owns its background tasks, that a list of tools with `bash` brings the three tools for tasks, and that a quit stops every task.
test_check_complexity.py | Checks each verdict of `scripts/checks/check_complexity.py` on made-up findings, with no run of ruff.
test_check_dead_code.py | Checks each verdict of `scripts/checks/check_dead_code.py` on made-up findings, with no run of knip or vulture.
test_cli_driver_workspace.py | Checks that a command-line driver runs in its session's workspace, for two sessions on one driver. The driver is a stand-in that prints where it runs.
test_compare_one_file.py | Checks that the comparison of one file reads that file alone, a new, an ignored and an unchanged one among them, and that a change made in the second of the commit is seen.
test_continue_from.py | Checks that the server continues a Claude Code session: from its last compaction, with its summary and every message after it, and without thinking, attachments and side chains.
test_daemon_control_determinism.py | Checks that the same change of a session, sent for two sessions, gives both the same manifest.
test_daemon_descriptor_bound.py | Checks that the server watches a terminal and a connection whose descriptors are numbered above 1024, and that it says when it must refuse a connection. Two tests open 1,150 descriptors first; one starts the server with a limit of 128 and holds 200 connections.
test_daemon_listen_queue.py | Checks that the server takes every connection of a hundred opened at once, on its socket and over TCP, before it accepts the first, and that the same burst fails with the short queue `socketserver` has by itself.
test_daemon_open_file_limit.py | Checks that the server, started with a limit of 256 open files, raises it and answers 300 connections held at once, and that it does not without the raise.
test_standard_bundle_by_default.py | Checks that a new session opens on the standard bundle, that a change of model reaches the model, and that only a driver with a system channel takes a cache layout.
test_dellm_slash.py | Checks that `/dellm` sent with a message records the skill with the turn and loads it before the model starts.
test_diff_repositories.py | Checks that a workspace outside every repository is compared through the repositories inside it, each with its own last commit.
test_driver_slash_pass_through.py | Checks that `//command` goes to a driver that takes slash commands as `/command`, with no prompt around it, and that the history leaves the turn out.
test_end_interrupts_running_turn.py | Checks that the end of a session interrupts its running turn first, and does not wait for it.
test_envelope_kinds_generated.py | Checks that the kinds written for the window are those substrate and the session register. `scripts/generate/gen_kinds.py` writes them again.
test_esc_while_a_long_session_loads.py | Checks, through the server and with nothing replaced, that an interrupt sent while a long session is still loading ends the turn.
test_file_bytes.py | Checks that any file opens as its bytes, a slice at a time, and that a large file that is not text is named as binary.
test_file_encodings.py | Checks that a text file opens in its own encoding, which the answer names, and that a file with a NUL byte stays binary.
test_file_lines.py | Checks that a text file of any size is read by lines, counted as the editor counts them, and that a very long line is sent in part.
test_file_write_encodings.py | Checks that a save writes the file in the encoding it names, with its mark and byte order, and a file that is not text byte for byte.
test_file_written_route.py | Checks that the server records an edit the service host has written, as it records its own, and writes nothing else.
test_files_list.py | Checks the list of files behind quick open: in and out of a repository, with the ignore files applied.
test_handler_dispatch.py | Checks which function answers each path and method, and with which arguments.
test_mcp_endpoint.py | Checks that the server hands each tool request of a driver to its session, and refuses a body that is not JSON.
test_hunks_any_encoding.py | Checks that a file in any encoding is compared as the text the editor shows, with the ranges git gives.
test_language_in_child.py | Checks that the language view is worked out in another process: its answer and its failures are those of this one, other requests are not slowed, and the child ends with the server or with the last request that waits for it.
test_language_route.py | Checks the route of the language view, and that its answer is kept until the record grows.
test_language_shift_route.py | Checks that a lasting change in the length of a model's replies reaches the language route. A scripted driver gives 22 short replies and then long ones.
test_default_guidance_level.py | Checks that a session that names no bundle gets its model's default guidance level, kept in its manifest, that a named bundle stays, and that `SessionStarted` records the class.
test_no_size_limit.py | Checks that a file of 5 MB is read, saved, compared and searched like a small one, in UTF-8, in Latin-1 and when it is not text.
test_old_tilde_workspace.py | Checks that a session whose manifest holds a workspace under `~` runs its driver in the user's home, and not in a folder of that name.
test_pair_coding_composite.py | Checks that a pair-coding run registers both sessions with their link, and that the end of the parent ends both.
test_create_in_a_plain_folder.py | Checks that a session created with `make_repository` false leaves its folder without a repository, and that any other makes one.
test_pty_routes.py | Checks what the routes of a command-line sign-in answer, refusals and their traces among them: the start, the stream of output and its exit, what is typed, and the close. The command is a script the test writes.
test_quit_clocks.py | Checks that the limits of a quit come in order, the sweep's, the server's and the app's, and that a session whose turn is stuck does not hold the sweep.
test_quit_queued_turn.py | Checks that a turn that waits behind a running one does not start once the quit has begun.
test_quit_stops_runs.py | Checks that nothing the program started outlives it: for four runs in flight at a SIGTERM, each driver's process is gone within a second of the server's exit, and each record is whole.
test_read_trace.py | Checks how `scripts/development/read_trace.py` joins the files of one launch in order, and a session's events to its record.
test_run_routes.py | Checks that the runs a session started are listed, and that one still working can be stopped. The run is a build whose driver sleeps.
test_server_agent_compat.py | Checks that `/api/agent` makes a session at its first request and sends later ones to it as turns.
test_server_applications.py | Checks the list of applications the server gives, and that it is empty without manifests.
test_server_composition.py | Checks that each setting of the server has one source: the role's prompt, the probe of a model, the default address, the catalog of models and the folder of the demo records.
test_server_daemon_shutdown.py | Checks that a shutdown ends every session on its record and in its manifest, passes over one that has ended, and goes on past one that fails.
test_server_long_state_path.py | Checks that a server whose state folder has a path too long for a socket says so and serves over TCP.
test_server_orphan_reaper.py | Checks that a server whose parent process is gone exits by itself.
test_session_routes.py | Checks the refusals and the edges of a session's routes, one test for each.
test_server_records_bundles.py | Checks the list of records without those of sessions, and the list of bundles.
test_server_security_boundary.py | Checks what a page of another site cannot do: a request with a foreign `Host` or `Origin` is refused, and a GET changes nothing. Jackson et al., "Protecting Browsers from DNS Rebinding Attacks", and RFC 9110, 9.2.1, give the two rules.
test_server_session_410_after_end.py | Checks that a turn is answered 410 for a deleted session, 404 for one that never was, and runs for one that has ended.
test_server_session_by_name.py | Checks that a session is found by its exact name, and that an unknown name is a 404.
test_server_session_create.py | Checks that a session is created with its manifest, and that a name already taken is a 409 with the id of its session.
test_server_session_create_tools.py | Checks the list of tools a session is created with.
test_server_session_delete.py | Checks that a deleted session loses its manifest and its name, keeps its record, and frees the name for another.
test_server_session_driver_params.py | Checks that a driver's parameters are changed, kept in the manifest and used in the next turn, and that an unknown one or a wrong type is refused.
test_server_session_end.py | Checks that the end of a session is recorded with its reason and its source, that its manifest says so, and that a later turn resumes it.
test_server_session_interrupt.py | Checks that an interrupt cancels the running model, says whether the cancel is on the record, and leaves the session ready for its next turn.
test_server_session_isolate.py | Checks that a session can be created in a folder of its own.
test_server_session_list.py | Checks that the list of sessions sorts them by their status, with the fields of each.
test_server_session_patch.py | Checks the change of a session's driver and name, in memory, on disk and after a new start, and what is refused: a name already taken, an unknown session, an empty change and a field that cannot change.
test_server_session_patch_bundle.py | Checks that a session's bundle can be changed or taken away, and that an unknown one is refused.
test_server_session_patch_guidance.py | Checks that a change of guidance sets the bundle of its level, that `auto` is the model's default, and that a refusal names the levels.
test_server_session_patch_per_turn.py | Checks that a session's reminder line can be changed and is kept in its manifest.
test_server_session_patch_tools.py | Checks that a session's list of tools can be changed and is used in the next turn, that an empty one allows every tool, and that anything but a list is refused.
test_server_session_queue_cap.py | Checks that a turn past the limit of waiting turns is refused at once with a 429, whoever holds the session's lock.
test_server_session_role.py | Checks that a session is created with its role and keeps it in its manifest.
test_server_session_sse.py | Checks that the stream of a session sends each event of its record, from the one asked for, and closes when the run has ended.
test_server_session_turn.py | Checks that a turn is run and recorded, that two sent at once run one after the other, and what is refused.
test_server_session_turn_context.py | Checks that a turn can put a slice of the session's record before its message, whose own text stays as it was sent.
test_server_shutdown_skips_fresh_sessions.py | Checks that a shutdown counts a session that never had a turn apart from failures, marks it ended, and leaves it so at the next start.
test_server_signals.py | Checks what the server traces when a session is created, a turn is taken, a request is refused, and a fault reaches the edge of a route.
test_server_sigterm.py | Checks that a SIGTERM to a real server ends every session and then the process.
test_server_topology_run.py | Checks the start of an application's run: to its end, for an unknown name, for an application that is a session, and without an input it needs.
test_server_topology_status.py | Checks that the state of a run that was not awaited can be asked for.
test_server_uds_transport.py | Checks that the server listens on its socket and over TCP, each by itself.
test_session_composite_cascade_delete.py | Checks that the deletion of a parent session deletes its children, and that every record stays.
test_session_composite_cascade_end.py | Checks that the end of a parent session ends its children on their records, and that a session without any ends alone.
test_workspace_diff.py | Checks the changes of a workspace since its branch's last commit against git itself, for edited, new, deleted and ignored files, and without touching its index.
test_file_hunks.py | Checks the changed ranges of one file against git's own: an edit, a new file, a removal, a file outside git and a path outside the workspace.
test_session_language_single_flight.py | Checks that requests at once for the language view of one record share one computation, and that each gets its failure too.
test_session_patch_fields_parity.py | Checks that every field the server says can be changed is one it changes.
test_boot_scan_preserves_ended.py | Checks that a session marked ended stays ended after a new start, whether its record is missing or torn.
test_first_turn_uses_run.py | Checks that the first turn of a session opens its record with `RunStarted`, that a later one goes on in the same run, that a session with no record takes nothing but a message, and that a torn record is refused.
test_workspace_search.py | Checks the search of a workspace with git: fixed text and patterns, case, ignored and binary files, a plain folder, a refused pattern and the limit of lines.
test_search_without_git.py | Checks the search without git: the ignore files, the folders it skips, files of any size, Python's patterns, whole words, globs and ranges, and the texts a replace works out.
test_search_unsaved_buffers.py | Checks that a search and a replace read the editor's unsaved text in place of the file on disk.
test_search_names_and_paths.py | Checks that a search finds files and folders by name and path, the best match first, and counts a folder it cannot read.
test_session_tasks_endpoints.py | Checks that a session's background tasks are listed and can be stopped, and that the model hears of it.
test_session_tool_suite_composition.py | Checks that every session gets substrate's tools, the session's own and `delegate`, as the topology is handed them.
test_shutdown_interrupts_running_turn.py | Checks that a quit interrupts a running turn before it ends the session.
test_signals_generated.py | Checks that the generated names of the vocabulary match it. `scripts/generate/gen_signals.py` writes them again.
test_tree_find.py | Checks the find by name of the file tree: files and folders, case ignored, letters in order or together, and the limit of files.
test_turn_attachments.py | Checks that what is attached to a message is recorded with its text as it was when sent: a file, a range of lines, an event, a folder and an image. A malformed attachment is refused before the turn waits.
test_attachments_by_reference.py | Checks that an attachment that cannot be read goes as one line that says why, and that only a path outside the workspace and a malformed attachment are refused.
test_selection_attachments.py | Checks the attachment of a selection, by lines or by columns, with the text the page shows.
test_workspace_files.py | Checks the list and the reading of a workspace's files: folders first, links shown and not followed, text with its line ends, and no path outside the workspace.
test_workspace_temp_paths.py | Checks that a folder for temporary files never enters the list of recent workspaces.
test_workspace_watch.py | Checks the watch of a workspace: what it holds for each file, what it leaves out, and the files it finds created, changed and deleted.
test_workspace_write.py | Checks that a save is recorded and then written, that a refused record leaves the file as it was, that a file changed since it was read is not overwritten, and what the file routes trace.
test_write_temp_hidden.py | Checks that the files the server writes on the way to a save are in no listing, watch or search, and that every other name is.
"""


def laid_out(text):
    lines = textwrap.wrap(text, width=97, break_long_words=False, break_on_hyphens=False)
    fits = len(lines) > 1 or len(text) <= 94
    return '"""' + "\n".join(lines) + ('"""\n' if fits else '\n"""\n')


files = subprocess.run(["git", "ls-files", "tests/*.py"], capture_output=True, text=True, check=True)
paths = {}
for path in map(Path, files.stdout.splitlines()):
    if path.name != "conftest.py" or path.parent.name == "tests":
        assert path.name not in paths, path
        paths[path.name] = path
for row in TEXTS.strip().splitlines():
    name, text = row.split(" | ", 1)
    path = paths[name]
    source = path.read_text(encoding="utf-8")
    lines, body = source.splitlines(keepends=True), ast.parse(source).body
    if ast.get_docstring(ast.parse(source)) is None:
        head = 0
        while lines[head].startswith("#"):
            head += 1
        lines[head:head] = [laid_out(text), "\n"]
    else:
        lines[body[0].lineno - 1 : body[0].end_lineno] = [laid_out(text)]
    path.write_text("".join(lines), encoding="utf-8")
PY
git diff --name-only -z -- tests | xargs -0 uv run --project . ruff format
```

2. What the program leaves to read. This prints nothing:

```
uv run --project . python - <<'PY'
import ast
import re
import subprocess
from pathlib import Path

HISTORY = re.compile(
    r"\bsprint|\bstage \d|\blens\b|\bcards? \d|\bcard's dual|\bwave [A-Z]\b|§|\b[FKU]\d{3}\b|\baudit\b|\bBefore:|"
    r"roadmap|REVIEW-|\bpiece[- ][A-Z]\b|\b20\d\d-\d\d-\d\d|\bPhase \d|postmortem|Architect",
    re.IGNORECASE,
)
files = subprocess.run(["git", "ls-files", "tests/*.py"], capture_output=True, text=True, check=True)
left = [
    path
    for path in files.stdout.splitlines()
    if HISTORY.search(ast.get_docstring(ast.parse(Path(path).read_text(encoding="utf-8"))) or "")
    or not ast.get_docstring(ast.parse(Path(path).read_text(encoding="utf-8")))
]
assert left == [], left
PY
```

A file it names is one an earlier card of this pass added or wrote again. The builder stops there and reports it (E4).

### Content assertions

- The program of step 2 exits 0.
- Nothing but descriptions changed:

```
uv run --project . python - <<'PY'
import ast
import subprocess
from pathlib import Path


def body(text):
    tree = ast.parse(text)
    if ast.get_docstring(tree) is not None:
        tree.body = tree.body[1:]
    return ast.dump(tree)


names = subprocess.run(["git", "diff", "HEAD", "--name-only"], capture_output=True, text=True, check=True)
for path in names.stdout.splitlines():
    old = subprocess.run(["git", "show", f"HEAD:{path}"], capture_output=True, text=True, check=True)
    assert path.startswith("tests/") and body(old.stdout) == body(Path(path).read_text(encoding="utf-8")), path
PY
```

- `uv run --project . ruff check --isolated --select D100,D400 tests` returns 0

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0

## observation contract

None; the second assertion proves that no line that runs changed.

## rules

- 8: a module opens with a sentence that says what it does, and no history. Git holds the history, and `process/` the sprints.

## done criteria

A reader of any file under `tests/` learns from its first lines what it checks, and nothing of when it was written.

## notes

The description of `test_standard_bundle.py` keeps the one command a person needs, and the two tests of generated files name the script that writes them again. `test_server_security_boundary.py` keeps its two sources, because they are the rules it checks.

Three files of `tests/harness/` and `tests/scripts/` speak of cards because cards are what their programs read. They stay.

What a long description told of the old code went with the old code. Where it told why a limit has its number, the number stands in the test.

`W505` holds descriptions to 100 columns, and the linter reads them in the first command.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One line of each file, one concept.
