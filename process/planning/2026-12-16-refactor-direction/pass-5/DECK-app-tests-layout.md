# Deck: the app's tests go to their folders, cards 941–957

The groups `app-tests-daemon` (145 files) and `app-tests-session` (230 files) of `CHUNKS.md`, and the 18 test files that earlier cards of pass 5 add. The cards move the files and change the paths that follow. They change no test's body but for a path, an import, a limit of time or a comment. The cards are written against substrate-ui `c8944615` and take each file as cards 381 to 900 leave it.

All but 956 are committed in substrate-ui; 956 is committed in substrate, before 957. They run in the order of their numbers, after 900. Numbers 958 to 960 are unused. The writers who bring the bodies to the standard come after 957, and quote each file at the place the map gives.

## Concerns

1. `tests/` mirrors the two sides and the scripts (comment 27; rule 10; the form, "Tests").
2. A test stands in the folder of the module whose behavior it checks. Its file is named for that behavior, and no name ends in a sprint's number.
3. No test, case or assertion is lost.
4. Everything that names a test by its path follows in the same card.

## The map

Paths are from `tests/`. An empty second column means that the name stays. "New" marks a file an earlier card of this pass adds, with its card.

### `support/` — 941; the last row 943

| Old path | New name |
| --- | --- |
| `_damaged_record.py` | `damaged_record.py` |
| `_file_routes.py` | `file_routes.py` |
| `_gate_repositories.py` | `gate_repositories.py` |
| `_language_stand_in.py` | `language_stand_in.py` |
| `_quit_daemon.py` | `quit_daemon.py` |
| `_quit_lock_holder.py` | `quit_lock_holder.py` |
| `_quit_stand_in_driver.py` | `quit_stand_in_driver.py` |
| `_reread.py` | `reread.py` |
| `_serving.py` | `serving.py` |
| `orchestration/support/ci_session.py` | |
| `orchestration/support/escape_guard.py` | |
| `orchestration/support/model_call_stubs.py` | |
| `orchestration/support/record_frames.py` | |
| `orchestration/support/registry_build.py` | |
| `orchestration/support/sandbox.py` | |
| `orchestration/support/session_build.py` | |
| `orchestration/support/session_turns.py` | |
| `orchestration/support/slow_predicate.py` | |
| `orchestration/support/text.py` | |
| `orchestration/support/tool_argument_calls.py` | |
| `orchestration/support/turn_threads.py` | |
| `orchestration/test_no_escape_guard.py` | |

### `fixtures/` — 942; the two tests 943

| Old path | New name |
| --- | --- |
| `fixtures/fake_cli.py` | |
| `fixtures/workspace_builder.py` | |
| `orchestration/fixtures/session_ci_topology.py` | |
| `orchestration/fixtures/test_defect_ci_topology_empty_turns.py` | `test_ci_topology_empty_turns.py` |
| `orchestration/session/test_scripted_session_declaration.py` | |

With them go the data of `orchestration/fixtures/`: `characterization/`, `heads/`, `name_map_session.json`, `parked_session.record/`, `pattern_records/`, `records/`, `sessions/`, `three_turns.json`, and `tool_args/skill_and_runs.json`, which stands beside `tool_args/substrate_tools.json`.

### The top of `tests/`

| Old path | New name |
| --- | --- |
| `conftest.py` | |

### `backend/workspace/` — 944

| Old path | New name |
| --- | --- |
| `test_compare_one_file_474.py` | `test_compare_one_file.py` |
| `test_diff_repositories_502.py` | `test_diff_repositories.py` |
| `test_file_bytes_463.py` | `test_file_bytes.py` |
| `test_file_encodings_462.py` | `test_file_encodings.py` |
| `test_file_lines_469.py` | `test_file_lines.py` |
| `test_file_routes_diff.py` | |
| `test_file_routes_guards.py` | |
| `test_file_routes_listing.py` | |
| `test_file_routes_read.py` | |
| `test_file_routes_search.py` | |
| `test_file_routes_watch.py` | |
| `test_file_routes_write.py` | |
| `test_file_write_encodings_465.py` | `test_file_write_encodings.py` |
| `test_file_written_route.py` | |
| `test_files_list_441.py` | `test_files_list.py` |
| `test_hunks_any_encoding_466.py` | `test_hunks_any_encoding.py` |
| `test_no_size_limit_471.py` | `test_no_size_limit.py` |
| `test_session_diff_412.py` | `test_workspace_diff.py` |
| `test_session_hunks_418.py` | `test_file_hunks.py` |
| `test_session_search_434.py` | `test_workspace_search.py` |
| `test_session_search_435.py` | `test_search_without_git.py` |
| `test_session_search_436.py` | `test_search_unsaved_buffers.py` |
| `test_session_search_442.py` | `test_search_names_and_paths.py` |
| `test_tree_find_437.py` | `test_tree_find.py` |
| `test_workspace_files_348.py` | `test_workspace_files.py` |
| `test_workspace_watch_349.py` | `test_workspace_watch.py` |
| `test_workspace_write_387.py` | `test_workspace_write.py` |
| `test_write_temp_hidden_467.py` | `test_write_temp_hidden.py` |

### `backend/sessions/` — 945

| Old path | New name |
| --- | --- |
| `test_attachment_images_460.py` | `test_attachment_images.py` |
| `test_cli_driver_workspace_114.py` | `test_cli_driver_workspace.py` |
| `test_continue_from_494.py` | `test_continue_from.py` |
| `test_create_refusals.py` | New, 640 |
| `test_daemon_control_determinism.py` | |
| `test_daemon_uses_standard_121.py` | `test_standard_bundle_by_default.py` |
| `test_damage_inside_a_record.py` | |
| `test_dellm_slash_122.py` | `test_dellm_slash.py` |
| `test_driver_slash_pass_through_123.py` | `test_driver_slash_pass_through.py` |
| `test_end_interrupts_running_turn_107.py` | `test_end_interrupts_running_turn.py` |
| `test_esc_while_a_long_session_loads.py` | |
| `test_event_stream_routes.py` | New, 636 |
| `test_harness_drivers_129.py` | `test_mcp_endpoint.py` |
| `test_language_in_child_722.py` | `test_language_in_child.py` |
| `test_language_route_168.py` | `test_language_route.py` |
| `test_language_shift_route_172.py` | `test_language_shift_route.py` |
| `test_model_class_278_daemon.py` | `test_default_guidance_level.py` |
| `test_patch_refusals.py` | New, 641 |
| `test_plain_folder_497.py` | `test_create_in_a_plain_folder.py` |
| `test_reread_language_characterization.py` | `test_language_answers.py` |
| `test_reread_tables_characterization.py` | `test_tasks_runs_and_children.py` |
| `test_run_routes_182.py` | `test_run_routes.py` |
| `test_server_agent_compat.py` | |
| `test_server_piece_b_review_folds.py` | `test_session_routes.py` |
| `test_server_session_410_after_end.py` | |
| `test_server_session_by_name.py` | |
| `test_server_session_create.py` | |
| `test_server_session_create_tools.py` | |
| `test_server_session_delete.py` | |
| `test_server_session_driver_params.py` | |
| `test_server_session_end.py` | |
| `test_server_session_interrupt.py` | |
| `test_server_session_isolate.py` | |
| `test_server_session_list.py` | |
| `test_server_session_patch.py` | |
| `test_server_session_patch_bundle.py` | |
| `test_server_session_patch_guidance_161.py` | `test_server_session_patch_guidance.py` |
| `test_server_session_patch_per_turn.py` | |
| `test_server_session_patch_tools.py` | |
| `test_server_session_queue_cap.py` | |
| `test_server_session_role.py` | |
| `test_server_session_sse.py` | |
| `test_server_session_tags.py` | |
| `test_server_session_turn.py` | |
| `test_server_session_turn_context.py` | |
| `test_session_composite_cascade_delete_225b.py` | `test_session_composite_cascade_delete.py` |
| `test_session_composite_cascade_end_225b.py` | `test_session_composite_cascade_end.py` |
| `test_session_language_single_flight.py` | |
| `test_session_patch_fields_parity_162.py` | `test_session_patch_fields_parity.py` |
| `test_session_tasks_endpoints_105.py` | `test_session_tasks_endpoints.py` |
| `test_turn_attachments_388.py` | `test_turn_attachments.py` |
| `test_turn_attachments_446.py` | `test_attachments_by_reference.py` |
| `test_turn_attachments_453.py` | `test_selection_attachments.py` |
| `test_turn_refusals.py` | New, 638 |
| `test_workspaces_route.py` | |

### `backend/`, its top — 946

| Old path | New name |
| --- | --- |
| `test_daemon_listen_queue.py` | |
| `test_daemon_open_file_limit.py` | |
| `test_handler_dispatch.py` | |
| `test_second_daemon_refused.py` | |
| `test_server_applications_223.py` | `test_server_applications.py` |
| `test_server_composition_111.py` | `test_server_composition.py` |
| `test_server_faults.py` | |
| `test_server_long_state_path_106.py` | `test_server_long_state_path.py` |
| `test_server_orphan_reaper_515.py` | `test_server_orphan_reaper.py` |
| `test_server_security_boundary_110.py` | `test_server_security_boundary.py` |
| `test_server_sigterm_109.py` | `test_server_sigterm.py` |
| `test_server_signals.py` | |
| `test_server_uds_transport.py` | |
| `test_stream_frames.py` | New, 645 |

### `backend/drivers/` — 946

| Old path | New name |
| --- | --- |
| `test_daemon_descriptor_bound.py` | |
| `test_pty_routes_characterization.py` | `test_pty_routes.py` |

### `backend/runs/` — 946

| Old path | New name |
| --- | --- |
| `test_api_record_projection.py` | |
| `test_assay_report_route.py` | |
| `test_pair_coding_composite_225c.py` | `test_pair_coding_composite.py` |
| `test_record_routes.py` | New, 642 |
| `test_runs_clear_during_start.py` | |
| `test_server.py` | `test_read_api.py` |
| `test_server_records_bundles.py` | |
| `test_server_topology_run_225a.py` | `test_server_topology_run.py` |
| `test_server_topology_status_225d.py` | `test_server_topology_status.py` |

### `backend/application_services/` — 947

| Old path | New name |
| --- | --- |
| `test_quit_clocks_519.py` | `test_quit_clocks.py` |
| `test_quit_queued_turn_699.py` | `test_quit_queued_turn.py` |
| `test_quit_stops_runs.py` | |
| `test_server_daemon_shutdown.py` | |
| `test_server_shutdown_skips_fresh_sessions.py` | |
| `test_shutdown_interrupts_running_turn_101.py` | `test_shutdown_interrupts_running_turn.py` |
| `orchestration/stopping/test_program_stop.py` | |
| `orchestration/stopping/test_work_refused_while_stopping.py` | |
| `orchestration/session/test_session_owners.py` | `test_program_owners.py` |

### `backend/applications/` — 947

| Old path | New name |
| --- | --- |
| `orchestration/applications/test_application_manifests.py` | |
| `orchestration/applications/test_builders.py` | |
| `orchestration/applications/test_one_shot_runs_report.py` | |
| `orchestration/applications/test_shipped_manifests.py` | |

### `command_line/` — 948

| Old path | New name |
| --- | --- |
| `orchestration/command_line/served_daemon.py` | |
| `orchestration/command_line/session_records.py` | |
| `orchestration/command_line/test_builder.py` | New, 434 |
| `orchestration/command_line/test_bundle_verbs.py` | |
| `orchestration/command_line/test_bundle_wizard.py` | |
| `orchestration/command_line/test_chat.py` | |
| `orchestration/command_line/test_chat_last_reply.py` | |
| `orchestration/command_line/test_chat_loop.py` | |
| `orchestration/command_line/test_chat_signals.py` | |
| `orchestration/command_line/test_chat_slash_commands.py` | |
| `orchestration/command_line/test_handoff_verb.py` | |
| `orchestration/command_line/test_language_verb.py` | |
| `orchestration/command_line/test_session_verbs.py` | |
| `orchestration/command_line/test_verbs_listed.py` | |

### `harness/` — 949

| Old path | New name |
| --- | --- |
| `test_build_breakdown.py` | |
| `test_harness_embedded_python.py` | |
| `test_harness_session_shapes_fixture.py` | |
| `test_observation_tool.py` | |
| `test_plan_waves.py` | |
| `test_store_compatibility.py` | |

### `scripts/` — 949

| Old path | New name |
| --- | --- |
| `test_check_baseline_gates.py` | |
| `test_check_complexity.py` | |
| `test_check_dead_code.py` | |
| `test_check_server_refs.py` | |
| `test_envelope_kinds_generated_096.py` | `test_envelope_kinds_generated.py` |
| `test_fold_entries.py` | |
| `test_installed_substrate_boundary.py` | |
| `test_read_trace.py` | |
| `test_runtime_packaging.py` | |
| `test_shell_scripts_name_real_modules.py` | |
| `test_signals_generated.py` | |
| `test_sync_kernel.py` | |
| `orchestration/session/test_parked_session_resumes.py` | |
| `scripts/test_run_report.py` | New, 856; it stands there already |
| `scripts/test_check_gate_index.py` | New, 894; it stands there already |

### `topologies/session/language_analysis/` — 950

| Old path | New name |
| --- | --- |
| `orchestration/language/test_defect_final_reply_rule.py` | `test_final_reply_rule.py` |
| `orchestration/language/test_language_intents.py` | |
| `orchestration/language/test_language_lines.py` | |
| `orchestration/language/test_language_lines_record_order.py` | |
| `orchestration/language/test_language_producer.py` | |
| `orchestration/language/test_language_view.py` | |
| `orchestration/language/test_settings.py` | |

### `topologies/session/language_analysis/text_measurement/` — 950

| Old path | New name |
| --- | --- |
| `language/test_language_drift_305.py` | `test_language_drift.py` |
| `language/test_language_measures_304.py` | `test_language_measures.py` |
| `language/test_language_windows_306.py` | `test_language_windows.py` |
| `language/test_lexicons_303.py` | `test_lexicons.py` |
| `language/test_numbers_are_pinned.py` | New, 555 |
| `language/test_profile_instrument.py` | |

### `topologies/session/language_analysis/text_measurement/catalog/` — 950

| Old path | New name |
| --- | --- |
| `language/test_catalog.py` | `test_measure_catalog.py` |

`language/__init__.py` goes: it only kept two files named `test_catalog.py` apart.

### `topologies/session/prompt_assembly/` — 951

| Old path | New name |
| --- | --- |
| `orchestration/prompts/test_changes_reach_next_prompt.py` | |
| `orchestration/prompts/test_compaction_clearing.py` | |
| `orchestration/prompts/test_compaction_counts_the_tools.py` | |
| `orchestration/prompts/test_compaction_follows_the_window.py` | |
| `orchestration/prompts/test_compaction_real_drivers.py` | |
| `orchestration/prompts/test_continued_as_history.py` | |
| `orchestration/prompts/test_continued_session_source.py` | |
| `orchestration/prompts/test_defect_model_named_by_command.py` | `test_model_named_by_command.py` |
| `orchestration/prompts/test_environment_baseline.py` | |
| `orchestration/prompts/test_fragment_source_failure.py` | |
| `orchestration/prompts/test_guidance_mid_session.py` | |
| `orchestration/prompts/test_guidance_texts_are_generic.py` | |
| `orchestration/prompts/test_history_by_reference.py` | |
| `orchestration/prompts/test_length_tone_controls.py` | |
| `orchestration/prompts/test_length_tone_real_model.py` | |
| `orchestration/prompts/test_memory.py` | |
| `orchestration/prompts/test_old_continuation_as_history.py` | |
| `orchestration/prompts/test_prompt_built_once.py` | |
| `orchestration/prompts/test_prompt_composition_real_model.py` | |
| `orchestration/prompts/test_prompt_fragment_bundle.py` | |
| `orchestration/prompts/test_prompt_fragment_interrupt.py` | |
| `orchestration/prompts/test_prompt_fragment_parent_context.py` | |
| `orchestration/prompts/test_prompt_fragment_role.py` | |
| `orchestration/prompts/test_prompt_fragment_tools_suite.py` | |
| `orchestration/prompts/test_prompt_window.py` | |
| `orchestration/prompts/test_reminder_line_and_session_changed.py` | |
| `orchestration/prompts/test_role_prompt_resolver.py` | |
| `orchestration/prompts/test_seed_alone_exceeds.py` | |
| `orchestration/prompts/test_session_compaction_real_model.py` | |
| `orchestration/prompts/test_session_open_fragments.py` | |
| `orchestration/prompts/test_system_channel.py` | |
| `orchestration/prompts/test_token_scale.py` | |
| `orchestration/prompts/test_tool_outputs_sent_once.py` | |
| `orchestration/prompts/test_transcript_final_once.py` | |
| `orchestration/session/test_attachments.py` | |
| `orchestration/session/test_handoff_control.py` | |
| `orchestration/session/test_record_shapes_both_read.py` | |

### `topologies/session/prompt_assembly/guidance_bundles/` — 951

| Old path | New name |
| --- | --- |
| `orchestration/bundles/test_bundle_listing.py` | |
| `orchestration/bundles/test_bundles.py` | |
| `orchestration/bundles/test_guidance_levels.py` | |
| `orchestration/bundles/test_shipped_bundles.py` | |
| `orchestration/bundles/test_standard_bundle.py` | |
| `orchestration/bundles/test_template_interpolation.py` | |
| `orchestration/bundles/test_wizard_templates.py` | |

### `topologies/session/prompt_assembly/model_skills/` — 951

| Old path | New name |
| --- | --- |
| `orchestration/skills/test_dellm.py` | |
| `orchestration/skills/test_skill_arguments.py` | |

### `topologies/session/build_and_review_runs/` — 952

| Old path | New name |
| --- | --- |
| `orchestration/session_runs/test_build.py` | |
| `orchestration/session_runs/test_callers_hold.py` | |
| `orchestration/session_runs/test_defect_held_run_predicate_budget.py` | `test_held_run_predicate_budget.py` |
| `orchestration/session_runs/test_review.py` | |
| `orchestration/session_runs/test_run_build_review_arguments.py` | |
| `orchestration/session_runs/test_run_session.py` | |
| `orchestration/session_runs/test_run_table_ownership.py` | |
| `orchestration/session_runs/test_tools_say_what_comes_next.py` | |
| `orchestration/session/test_defect_run_report_git_failure.py` | `test_run_report_git_failure.py` |
| `orchestration/stopping/test_runs_in_their_windows.py` | |
| `test_app_cli_folder_115.py` | `test_app_cli_folder.py` |

### `topologies/session/child_session_delegation/` — 952

| Old path | New name |
| --- | --- |
| `orchestration/delegation/test_delegate_arguments.py` | |
| `orchestration/delegation/test_delegate_child_session.py` | |
| `orchestration/delegation/test_delegate_failures.py` | New, 519 |
| `orchestration/delegation/test_delegate_reaches_an_ended_or_vanished_session.py` | |
| `orchestration/delegation/test_delegate_schema.py` | |
| `orchestration/delegation/test_delegate_standing_real_model.py` | |
| `orchestration/delegation/test_delegate_to_named_session.py` | |
| `orchestration/delegation/test_delegate_via_standing_session.py` | |

### `topologies/session/model_drivers/` — 952

| Old path | New name |
| --- | --- |
| `orchestration/drivers/conftest.py` | |
| `orchestration/drivers/test_cli_reasoning_argv.py` | |
| `orchestration/drivers/test_command_line_context_tokens.py` | |
| `orchestration/drivers/test_context_tokens_cache.py` | |
| `orchestration/drivers/test_context_tokens_lookup_real_model.py` | |
| `orchestration/drivers/test_context_window.py` | |
| `orchestration/drivers/test_driver_effort_and_cache.py` | |
| `orchestration/drivers/test_harness_driver_profiles.py` | |
| `orchestration/drivers/test_harness_driver_streams.py` | |
| `orchestration/drivers/test_model_classes.py` | |
| `orchestration/drivers/test_ollama_probe_failure_report.py` | |
| `orchestration/drivers/test_ollama_probe_one_request.py` | |
| `orchestration/drivers/test_ollama_reasoning_request.py` | |
| `orchestration/drivers/test_roster_discovery.py` | |
| `orchestration/drivers/test_roster_reasoning_levels.py` | |
| `orchestration/mcp_channel/test_defect_closed_loop.py` | `test_mcp_closed_loop.py` |
| `orchestration/mcp_channel/test_mcp_channel.py` | |
| `orchestration/session/test_driver_call_outcomes.py` | New, 517 |
| `orchestration/session/test_model_thinking.py` | |
| `orchestration/session/test_respond_streaming_frames.py` | |

### `topologies/session/session_tools/` — 952; the last row 943

| Old path | New name |
| --- | --- |
| `orchestration/tools/test_count_arguments.py` | |
| `orchestration/tools/test_list_tools.py` | |
| `orchestration/tools/test_run_topology.py` | |
| `orchestration/tools/test_substrate_tool_arguments.py` | |
| `orchestration/tools/test_substrate_tools_comprehension_real_model.py` | |
| `test_background_tasks_daemon_103.py` | `test_background_task_tools.py` |
| `orchestration/session/test_sandboxed_tool_spawn_real_model.py` | |

### `topologies/session/session_management/` — 953

| Old path | New name |
| --- | --- |
| `orchestration/background_work/test_background_work.py` | |
| `orchestration/background_work/test_session_end_stops_tasks.py` | |
| `orchestration/background_work/test_task_table_owner.py` | |
| `orchestration/registry/test_registry_consolidated.py` | `test_session_rules.py` |
| `orchestration/registry/test_registry_core.py` | `test_sessions.py` |
| `orchestration/session/test_session_continued.py` | |
| `orchestration/session_ending/test_session_ending.py` | |
| `orchestration/test_state_folders.py` | |
| `orchestration/workspace/test_plain_folder.py` | |

### `topologies/session/session_management/session_catalog/` — 953

| Old path | New name |
| --- | --- |
| `orchestration/registry/test_boot_scan_concurrent.py` | |
| `orchestration/registry/test_boot_scan_restart.py` | |
| `orchestration/registry/test_by_name.py` | |
| `orchestration/registry/test_catalog.py` | `test_session_catalog.py` |
| `orchestration/registry/test_driver_parameters.py` | New, 570 |
| `orchestration/registry/test_end_callbacks.py` | |
| `orchestration/registry/test_manifest_on_disk.py` | |
| `orchestration/registry/test_name_collision.py` | |
| `orchestration/registry/test_name_index.py` | |
| `test_session_registry_boot_scan_preserves_ended.py` | `test_boot_scan_preserves_ended.py` |

### `topologies/session/session_management/session_creation/` — 953

| Old path | New name |
| --- | --- |
| `orchestration/opening/test_claude_code_transcript.py` | |
| `test_old_tilde_workspace_159.py` | `test_old_tilde_workspace.py` |
| `test_session_tool_suite_composition_228.py` | `test_session_tool_suite_composition.py` |

### `topologies/session/session_records/` — 953

| Old path | New name |
| --- | --- |
| `orchestration/delegation/test_delegate_context_slice.py` | |
| `orchestration/records/test_record_catalog_cache.py` | |
| `orchestration/records/test_record_views.py` | New, 445 |
| `orchestration/session/test_session_record_turns.py` | |

### `topologies/session/session_records/run_lineage/` — 953

| Old path | New name |
| --- | --- |
| `orchestration/runs/test_parent_links.py` | |
| `orchestration/runs/test_run_record.py` | |

### `topologies/session/session_inputs/` — 953

| Old path | New name |
| --- | --- |
| `orchestration/inputs/test_cancel_wait.py` | |
| `orchestration/registry/test_append_event.py` | |
| `orchestration/registry/test_interrupt_pending.py` | |
| `orchestration/registry/test_running_handles.py` | |
| `orchestration/session/test_interrupt_during_bootstrap.py` | |
| `test_attachment_marks_452.py` | `test_attachment_marks.py` |

### `topologies/session/workspace_access/` — 953

| Old path | New name |
| --- | --- |
| `orchestration/workspace/test_defect_existing_branch.py` | `test_existing_branch.py` |
| `orchestration/workspace/test_recent_workspaces.py` | New, 580 |
| `orchestration/workspace/test_workspace.py` | |
| `orchestration/workspace/test_workspace_folder.py` | |
| `test_workspace_temp_paths_093c.py` | `test_workspace_temp_paths.py` |

### `topologies/session/turn_execution/` — 954

| Old path | New name |
| --- | --- |
| `orchestration/registry/test_lazy_turn_index.py` | |
| `orchestration/registry/test_turn_lock_timeout.py` | |
| `orchestration/session/test_run_sequence.py` | |
| `orchestration/session/test_session_turn_numbering.py` | |
| `orchestration/session/test_turn_failure_state.py` | |
| `orchestration/turns/test_defect_turn_predicate_budget.py` | `test_turn_predicate_budget.py` |
| `orchestration/turns/test_dispatcher.py` | |
| `orchestration/turns/test_handles.py` | |
| `orchestration/turns/test_queue.py` | |
| `orchestration/turns/test_threads.py` | |
| `orchestration/turns/test_turn_input.py` | New, 447 |
| `orchestration/turns/test_turn_moments.py` | |
| `test_session_registry_first_turn_uses_run.py` | `test_first_turn_uses_run.py` |

### `topologies/session/views/` — 954

| Old path | New name |
| --- | --- |
| `orchestration/bundles/test_bundle_style_stack.py` | `test_old_style_fragments.py` |
| `orchestration/prompts/test_harness_prompt_measured.py` | |
| `orchestration/prompts/test_turn_counted_once.py` | |
| `orchestration/session/test_defect_turn_state_view.py` | `test_turn_state_view.py` |
| `orchestration/session/test_session_views.py` | New, 463 |
| `orchestration/session/test_turn_state_advance.py` | |

### `topologies/session/producers/` — 954

| Old path | New name |
| --- | --- |
| `orchestration/session/test_defect_seed_warning_fraction.py` | `test_seed_warning_fraction.py` |

### `topologies/session/session_vocabulary/` — 954

| Old path | New name |
| --- | --- |
| `orchestration/language/test_language_vocabulary.py` | |
| `orchestration/session/test_session_vocabulary_constants.py` | |
| `orchestration/session/test_trigger_names.py` | |
| `orchestration/session_runs/test_run_vocabulary.py` | |

### `topologies/session/`, its top — 955; the first five rows 943

| Old path | New name |
| --- | --- |
| `orchestration/conftest.py` | |
| `orchestration/session/test_sandboxed_tool_execution_real_model.py` | |
| `orchestration/session/test_sandboxed_tool_network_real_model.py` | |
| `orchestration/session/test_sandboxed_tool_read_real_model.py` | |
| `orchestration/session/test_sandboxed_tool_write_real_model.py` | |
| `orchestration/applications/test_golden_master.py` | |
| `orchestration/background_work/test_background_bash_real_model.py` | |
| `orchestration/background_work/test_background_notice.py` | |
| `orchestration/background_work/test_background_notice_real_model.py` | |
| `orchestration/prompts/test_compaction_vocabulary.py` | |
| `orchestration/prompts/test_prompt_vocabulary.py` | |
| `orchestration/session/test_harness_calls_recorded.py` | |
| `orchestration/session/test_harness_reasoning_frames.py` | |
| `orchestration/session/test_harness_tool_calls.py` | |
| `orchestration/session/test_interrupt_end_to_end.py` | |
| `orchestration/session/test_kind_names.py` | |
| `orchestration/session/test_native_streaming_frames.py` | |
| `orchestration/session/test_reply_and_return.py` | |
| `orchestration/session/test_reply_usage_real_model.py` | |
| `orchestration/session/test_session_declared.py` | |
| `orchestration/session/test_session_errors_name_the_value.py` | |
| `orchestration/session/test_session_exit_no_model_call.py` | |
| `orchestration/session/test_session_producers.py` | |
| `orchestration/session/test_session_scripted_record.py` | |
| `orchestration/session/test_session_started_instrument.py` | |
| `orchestration/session/test_session_topology_failure_modes.py` | |
| `orchestration/session/test_session_topology_order.py` | |
| `orchestration/session/test_session_topology_refuses_all_completed.py` | |
| `orchestration/session/test_session_topology_scripted_turns.py` | |
| `orchestration/session/test_session_topology_three_turns.py` | |
| `orchestration/session/test_settings_change.py` | |
| `orchestration/session/test_termination_set_once.py` | |
| `orchestration/session/test_tool_progress.py` | New, 389 |
| `orchestration/session/test_turn_returns_once_under_streaming_guard.py` | |
| `orchestration/test_modules_import_alone.py` | |
| `orchestration/vocabulary/test_refusals.py` | |

### The three files placed by the supervisor's ruling — 956 and 957

| Old path | New place | Why |
| --- | --- | --- |
| `orchestration/background_work/test_background_four_steps.py` | substrate, `tests/substrate_tools/test_background_server.py` | It checks the tools of `substrate_tools` and nothing of the app. 956 writes it there, 957 takes it out here |
| `orchestration/session/test_parked_session_record_sources_agree.py` | `topologies/session/session_records/`, by 957; the name stays | It checks that a session's record reads the same from each source |
| `test_substrate_import_boundary.py` | the top of `tests/`, where it stands; no card moves it | It checks the modules at the root, as `tests/test_structure.py` does in substrate |

Card 957 leaves no `tests/orchestration/`, and asserts so.

Three tests check a helper or a fixture of the tests. The form names no test in `support/` or `fixtures/`, but its rule does: a test goes to the folder of the module it checks. So `test_no_escape_guard.py` is in `support/`, and `test_ci_topology_empty_turns.py` and `test_scripted_session_declaration.py` in `fixtures/`, where the first of the two stood before.

## Searches

Run from the root of substrate-ui at `c8944615`.

**S1. The files.** `git ls-files 'tests/*.py' | wc -l`: 375, as `CHUNKS.md` lists them. The "Files created" of cards 381 to 900 add 18. The map has 392 rows: 374 and 18. `tests/language/__init__.py` goes, and one test goes to substrate, so 391 files are left in the app.

**S2. How the tests import.** `pytest.ini` names no import mode, so it is `prepend`. `git ls-files 'tests/*.py' | xargs -n1 basename | sort | uniq -d`: `conftest.py` and `test_catalog.py`. The second stood twice, and `tests/language/__init__.py` kept the two apart. Unique names hold in every other folder, and after card 950 in all.

**S3. The helpers.** `git grep -lP '^\s*from _(…) import '` over `tests` and `harness`: 100 files. `git grep -hoP '^\s*from (support|fixtures)\b[\w.]*'` over `tests`, `scripts` and `harness`: 188 lines, which keep their words, because `tests/` is on the path.

**S4. Places a test works out from its own.** `git grep -nE '__file__' -- 'tests/*.py'`, with the same search in cards 381 to 900 for what they change. Each card rewrites those of the files it moves, and an assertion counts the folders.

**S5. What names a test by its path.** `git grep -nE 'tests/(test_|_|orchestration|language|fixtures)'` outside `tests/` and history: `names.json` and `private_imports.json` of the baselines; `smallest_test_set.ts`; `gen_kinds.py` and `gen_signals.py` with the files they write; `gen_ci_records.py` and `gen_parked_session_record.py`; three comments of `harness/shakeout/`, one of the parity gate, one of `sent_attachments.ts`; `launch/README.md`; 18 rows of `WORKING_AGREEMENT.md` that are not its log; one line of the app's runbook.

**S6. What names `tests/` alone, and does not change.** `package.json`, `.github/workflows/ci.yml`, `.coveragerc`, `ruff.toml`, `.importlinter`, `.pre-commit-config.yaml`, `scripts/release/release.sh`. `setup.cfg`, `mypy.ini`, `vulture_whitelist.py` and `mutate_changed.sh` name no test. Substrate's commit hook reads `*.py`, `scripts` and the window of the app, and no test.

**S5a. What names a folder of the old tests and no file.** A command that rewrites the paths of moved files passes over these. `git grep -nP 'tests/(orchestration|language)(?!/[\w/.-]*\.py)|"orchestration"'` over the app at `c8944615` without history, and the same names in every card before 941, read for what a card writes into a file:

| Where | Card |
| --- | --- |
| `backend/applications/README.md`, "Tests", as card 608 writes it | 947, by hand |
| `tests/orchestration/fixtures/…` in three rows of `WORKING_AGREEMENT.md` and in docstrings, and the two generators as 887 leaves them | 942 |
| `tests/orchestration/` in the row of the escape guard | 943 |
| `smallest_test_set.ts` | 941, 942, 955 |
| `"orchestration"` in `tests/conftest.py` and `tests/test_server.py` | 942; the word that 943 writes, 957 |

`launch/README.md` names `tests/orchestration/delegation` today; card 608 writes the file anew without it. In the other cards before 941 such a name stands in a command, a list of files or a probe, and goes into no file. The last assertion of 957 refuses any that is left.

**S7. Documents that stay.** Five files of `docs/language/` name `tests/test_language_…` of substrate, from before the module came to the app.

## Cards

| Card | Slug | Files moved | Prerequisites |
| --- | --- | --- | --- |
| 941 | the-helpers-of-the-tests-are-in-support | 21 | 381–900, 901–939 |
| 942 | the-fixtures-of-the-tests-are-in-one-folder | one module and the data | 854, 887, 941 |
| 943 | the-limit-of-a-test-is-set-by-its-folder | 9 | 941, 942 |
| 944 | the-tests-of-the-workspace-routes-have-their-folder | 28 | 941, 943 |
| 945 | the-tests-of-the-session-routes-have-their-folder | 55 | 941–943 |
| 946 | the-tests-of-the-server-its-drivers-and-its-runs-have-their-folders | 25 | 941–943 |
| 947 | the-tests-of-the-services-and-the-applications-have-their-folders | 13 | 608, 613, 617–619, 941–943 |
| 948 | the-tests-of-the-command-line-have-their-folder | 14 | 434–440, 941–943 |
| 949 | the-tests-of-the-harness-and-the-scripts-have-their-folders | 19 | 851–865, 876–895, 900, 901–939, 941–943 |
| 950 | the-tests-of-the-language-analysis-have-their-folders | 14 | 555, 941–943 |
| 951 | the-tests-of-the-prompt-have-their-folders | 46 | 941–943 |
| 952 | the-tests-of-the-runs-the-drivers-and-the-tools-have-their-folders | 45 | 941–943, 947 |
| 953 | the-tests-of-the-sessions-and-their-records-have-their-folders | 39 | 941–943, 945, 950 |
| 954 | the-tests-of-the-turn-the-views-and-the-vocabulary-have-their-folders | 24 | 941–943, 950–953 |
| 955 | the-tests-of-the-session-itself-have-their-folder | 31 | 941–954 |
| 956 | a-server-in-the-background-is-tested-with-the-tools, in substrate | one new test | 061, 065, 066, 081, 324 |
| 957 | the-old-folder-of-the-session-tests-is-gone | one, and one removed | 942, 943, 953, 955, 956 |

Every card writes down the names pytest collects before it moves a file, and compares them after. Two runs of the collection at `c8944615` gave the same 2,301 names.

A move that commands make whole is one card (direction 25), so a card holds more than two files. C3 holds for what changes code: card 943 and the function in card 955.

## The limit of 30 seconds

`tests/orchestration/conftest.py` gives each test beside it 30 seconds, unless the test has a `timeout` mark. Card 943 names the folders in `tests/conftest.py` instead.

- No test loses the limit. Three files go to `backend/application_services/`, which has none, because its tests wait for a real server to end; card 947 marks the three. `test_parked_session_resumes.py` has a mark already.
- Some tests gain it: those of `tests/language/`, and eight files from the top of `tests/` that check a module of the session. The eight and `tests/language/` ran together at `c8944615`: 142 passed, one skipped, in 13.9 seconds, the slowest test in 1.92. `test_attachment_marks_452.py` was among them. `test_numbers_are_pinned.py`, which card 555 adds, has not been run.

## Gaps filled

| Gap | Filled so | Ground |
| --- | --- | --- |
| Unique names, or an `__init__.py` in every folder | unique names | pytest, "Good Integration Practices", as the plan quotes it; it is how 374 of the 375 files stand today |
| A folder of the package inside a folder | a folder of tests inside a folder | rule 10, "mirror the package" |
| `scripts/` has five folders | `tests/scripts/` is one | the form's tree; cards 856 and 894 put tests there |
| `served_daemon.py`, `session_records.py` | beside the tests of the command line | rule 7: `support/` is for helpers several folders share |
| `session_ci_topology.py`, `workspace_builder.py`, `fake_cli.py` | `fixtures/` | the form names `support/` for other files; these stand in folders named `fixtures` |
| Tests that run a whole session and call no other module of it | the top of `topologies/session/` | the module they call is `topology.py` |
| `test_parked_session_resumes.py` | `scripts/` | the plan: "it follows the script" |
| Names that tell of a defect, a review or a characterization | the behavior | "A file is named for that behavior" |

## The ten sets for the next writers

By whole folders. The lines are those of `c8944615`, with the new files as their cards write them: 49,465 in all, 4,947 for a set on the average.

| Set | Folders under `tests/` | Files | Lines |
| --- | --- | --- | --- |
| 1 | `backend/sessions/` | 55 | 7,004 |
| 2 | `backend/workspace/` (3,713), `backend/applications/` (700) | 32 | 4,413 |
| 3 | the top of `backend/` (2,054), `backend/drivers/` (778), `backend/runs/` (1,297), `backend/application_services/` (1,258) | 34 | 5,387 |
| 4 | `command_line/` (1,184), `harness/` (724), `scripts/` (2,509) | 35 | 4,417 |
| 5 | the top of `tests/`: `conftest.py` (192) and `test_substrate_import_boundary.py` (72); `support/` (1,549), `fixtures/` (453), `topologies/session/language_analysis/` with its two folders (1,440), `views/` (820), `producers/` (57), `session_vocabulary/` (378) | 54 | 4,961 |
| 6 | `topologies/session/prompt_assembly/` with its two folders | 46 | 5,061 |
| 7 | the top of `topologies/session/` | 36 | 4,781 |
| 8 | `topologies/session/build_and_review_runs/` (1,956), `child_session_delegation/` (1,758), `turn_execution/` (1,239) | 32 | 4,953 |
| 9 | `topologies/session/model_drivers/` (2,451), `session_tools/` (1,747) | 27 | 4,198 |
| 10 | `topologies/session/session_management/` with its two folders (2,260), `session_records/` with `run_lineage/` (701), `session_inputs/` (908), `workspace_access/` (421) | 40 | 4,290 |

- Set 1 is one folder, and cannot be cut by whole folders. It is 42 per cent over the average.
- Sets 1, 5, 6, 7 and 10 have more than the 35 files of S1.
- Set 5 has the helpers that every other set imports. A change of a helper's name or arguments there reaches the other nine, so those cards run before theirs, or keep the names.

### Files that hold two subjects

Each is moved whole to the folder of the first. The next writers cut them.

| File | Besides its own folder's subject |
| --- | --- |
| `backend/drivers/test_daemon_descriptor_bound.py` | the watch (`backend/workspace/`), refused accepts (the top of `backend/`) |
| `backend/runs/test_read_api.py` | a worktree of a session, `/api/models`, the static page |
| `backend/test_server_composition.py` | a session's role, the probe of a model, the catalog of the command-line drivers, the demo records |
| `backend/test_server_security_boundary.py` | the diff of a worktree, names of bundles and roles, the sign-in |
| `topologies/session/build_and_review_runs/test_app_cli_folder.py` | the folder of an application's run |
| `topologies/session/build_and_review_runs/test_runs_in_their_windows.py` | an application's run in the same windows |
| `topologies/session/model_drivers/test_harness_driver_profiles.py` | the scan of every shipped folder for addresses and attribution |
| `topologies/session/prompt_assembly/test_handoff_control.py` | the count of topology calls (`session_records/`) |
| `topologies/session/prompt_assembly/test_record_shapes_both_read.py` | the replies of a turn (`session_records/`) |
| `topologies/session/prompt_assembly/guidance_bundles/test_wizard_templates.py` | `bundle create --wizard` (`command_line/`) |
| `topologies/session/session_records/test_delegate_context_slice.py` | the prefix of a delegated task |
| `topologies/session/session_tools/test_background_task_tools.py` | the stop of the program |
| `topologies/session/session_tools/test_sandboxed_tool_spawn_real_model.py` | `delegate` |
| `topologies/session/session_vocabulary/test_language_vocabulary.py`, `test_run_vocabulary.py` | events that go out and come back |
| `topologies/session/test_prompt_vocabulary.py` | the sources of a prompt (`session_vocabulary/`) |
| `topologies/session/turn_execution/test_lazy_turn_index.py`, `test_session_turn_numbering.py` | the scan of a record (`session_catalog/`) |
| `topologies/session/views/test_harness_prompt_measured.py` | a session that compacts its prompt |
| `topologies/session/views/test_old_style_fragments.py` | the old name of a source (`session_vocabulary/`) |

## Cross-package

- **`closing`, the runbook.** `RUNBOOK.md` of this planning folder, "With a real model", names three tests at their old places:

| Old path | New path | Card |
| --- | --- | --- |
| `tests/orchestration/drivers/test_harness_driver_profiles.py` | `tests/topologies/session/model_drivers/test_harness_driver_profiles.py` | 952 |
| `tests/orchestration/prompts/test_length_tone_real_model.py` | `tests/topologies/session/prompt_assembly/test_length_tone_real_model.py` | 951 |
| `tests/orchestration/prompts/test_compaction_real_drivers.py` | `tests/topologies/session/prompt_assembly/test_compaction_real_drivers.py` | 951 |

- **`closing`, the structure test.** It meets a test in `tests/support/`, two in `tests/fixtures/`, and `test_substrate_import_boundary.py` at the top of `tests/`. `tests/` has folders inside folders, as the package has.
- **Substrate.** Card 956 adds one test to `tests/substrate_tools/`. It starts `curl`, as no other test there does.
- **`harness`.** Cards 901 to 939 are written with `_quit_daemon` and `_damaged_record`, and run first. Card 941 changes those imports. `observe.py` keeps `tests` on its path.
- **The next writers.** The line `tests/**` of `ruff.toml` stays as card 900 leaves it. `test_language_lines.py` has a `ROOT` that nothing reads. Several docstrings still tell of sprints.

## Not done

- No card was applied to a tree, and no card's commands were run as a whole. Their checks are first run by the builder. The new test of 956 was run alone, under today's module names.
- The tests with a live model are collected by the cards and not run. They run at the close (G1).

## How it was read, and the probes

Read whole with Read: the standard, first, in one Read, and its template; the runbook, the directions, the plan, the checklist and the app's form; of the kit its documents at the top, `foundations/`, `grammar/`, `templates/`, and the four documents of `example/`. `AGENTS.md` and `CLAUDE.md` of the kit came as the session loads them. `handoffs/`, `lib/sdd.py` and the sprints, tests and code of `example/` were printed with `cat`.

Read whole, most of them printed: the three `conftest.py`, the nine `tests/_*.py`, the twelve of `support/`, `session_ci_topology.py`, `served_daemon.py`, `session_records.py`, `smallest_test_set.ts`, and the three tests card 947 changes by hand.

Read in part. Of `CHUNKS.md`, the table, the two groups of tests and the settings. Of `WORKING_AGREEMENT.md`, "Comments", "Tone canon", "Build and verification commands" and "Observation contract environment", printed with their longest lines cut, and the rows that name a test. Of the decks and cards of the other groups, the lines that name `tests/`, with cards 602, 617, 618, 851, 854, 887 and 900 at more length.

Of the test files, a script printed each one's docstring (its first 330 characters), its imports from the app and the names of its tests (the first 420 characters). Where those did not settle the folder, the file was opened: 13 of them, most of them whole, and 16 more at the lines that call the app. The placement of the others rests on the printout.

Probes, in the scratch folder:

- A tree of typed files with `backend/`, `command_line/`, `topologies/session/` and `scripts/` beside folders of tests of the same names. Each import found the package, `scripts.generate` was found through two folders named `scripts`, and `from session_records import …` found the module beside its test with a folder `session_records/` elsewhere on the path. Two tests of one name stopped the collection with "import file mismatch".
- A git repository of typed files for the command that rewrites the paths of moved files. It changed the paths, a file name in prose and the import inside a string; it left a row that opens with a date and a path of `../substrate/`.
- The check of the limit, on the same files: exit 0 where each test has a mark, 3 where one has none.
- The new file of 956, typed there with the names of today's substrate: one test passed in 0.13 seconds, and ruff's check and format found nothing. Card 081 was read whole for the test beside it.
- A script read the `git mv` lines of cards 941 to 955 and followed them in memory. Every file ends where the map says, the counts in the cards are right, and no path meets another. It also passed the shell blocks through `bash -n`. It changed no card.
