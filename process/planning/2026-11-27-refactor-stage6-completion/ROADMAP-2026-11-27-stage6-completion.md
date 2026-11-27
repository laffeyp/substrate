# Stage 6 completion — model interface — roadmap, requirements, breakdown

2026-11-27. Stage 6 of `SEQUENCE-2026-11-09-substrate-refactor.md` was recorded complete and was not (BLACKBOARD 2026-11-27 FAILURE entry). This epic finishes it, from the design paper `RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` §"The `Responder` interface" (lines 386–407) and SEQUENCE stage 6, in both repositories. The grounds for each form are that section of the design paper.

## What is already done (stages' worth of commits through `2ad32f3c`, behavior-preserving)

The capability Protocols exist (`ToolCallingResponder`, `StreamingResponder`, `DriverMetadata`, `ModelIntrospection`), every external `getattr` probe of a responder in substrate became a typed `isinstance`, `call_responder`/`call_responder_metered`/`_has_system_channel` are removed, `respond_to(request: ModelRequest) -> ModelResponse` exists on every adapter, and system text is a `ModelRequest` field. The golden master is byte-identical and `ci_local.sh 3.14` is green including realmodel.

## What stage 6 still requires (the gaps this epic closes)

From the design paper, "the sync and metered duplicates disappear into one method," "CI stand-ins moved behind `ScriptedResponder`," and the done-when "No `getattr` probe of a Responder remains in **either** repository."

### Requirements (research from the code, 2026-11-27)

**R1 — one method, not two.** `protocols.py:50` `Responder` still declares `respond(self, prompt: str) -> str`. `adapters/models.py:126` `MeteredResponder` declares `respond_to(request) -> ModelResponse`, and `:140` `_MeteredSeam(Responder, MeteredResponder)` props the two apart. Every adapter carries both (`DeterministicResponder` :254/:269, `OllamaResponder` :539/:560, `CliResponder` :769/:936). Call sites: 32 `.respond_to(`, 11 base `.respond(` in `src/`. The design wants one method on `Responder`, `respond(request: ModelRequest) -> Reply`, that always returns usage; `ModelResponse` is that `Reply`. The narrow Protocols `StreamingResponder`/`ToolCallingResponder` should inherit `Responder` (design lines 396–401).

**R2 — ScriptedResponder.** 38 test files define a respond/respond_to double; 20 now use the `tests/support/scripted_respond_to.py` helper added during the failed run. The design wants one `ScriptedResponder` stand-in (target tree: `testing.py`, "shared stand-ins"), and `DeterministicResponder`'s byte-identical-CI special path moved into its own `respond` (design line 405).

**R3 — substrate-ui, paired.** `../substrate-ui/substrate_boundary.py` re-exports `CliResponder`, `DeterministicResponder`, `OllamaResponder` (constructors unchanged per SEQUENCE line 65). Live `getattr` probe of a responder: `../substrate-ui/harness/fixtures/code/models.py:734` `bool(getattr(responder, "system_channel", False))` — this is why the done-when fails in substrate-ui now. Responder test doubles calling `.respond(prompt)`: `test_language_shift_route_172.py`, `test_driver_slash_pass_through_123.py`, `test_end_interrupts_running_turn_107.py`, `test_shutdown_interrupts_running_turn_101.py`, `test_server_piece_b_review_folds.py`, `harness/fixtures/code/models.py`; plus `.respond("...")` callers in `test_driver_profile_120.py`, `test_old_tilde_workspace_159.py`. (The `build/python/.../site-packages/substrate/` copy is the bundled wheel, rebuilt by `fetch-python-runtime.sh`; not edited.)

## Breakdown

Branch by Abstraction + Parallel Change (expand → migrate → contract), the design paper's named techniques for this part. Each card ≤2 files / one concept where it can be; a chain where it cannot; every card graded on the full gate `ci_local.sh 3.14` (realmodel included) because that is what caught the earlier escapes, and on the golden master for byte-identity.

- **Chain M — the one method (substrate).**
  - M1 (expand): widen base `Responder` to `respond(self, request: ModelRequest) -> ModelResponse` as the one metered method; the narrow Protocols inherit `Responder`; keep the old `respond(prompt)->str` and `respond_to` beside it for the migration (both delegate), `_MeteredSeam` stays for now. Golden master byte-identical.
  - M2–Mk (migrate): move the 32 `respond_to` call sites and the 11 base `respond(prompt)` call sites onto the one `respond(request)`, in groups of ≤2 files, each a card.
  - Mlast (contract): remove the old `respond(prompt)->str`, `MeteredResponder`, `_MeteredSeam`; `respond_to` is gone or an alias removed. No two methods remain.
- **Chain S — ScriptedResponder (substrate).** Create the one stand-in; move `DeterministicResponder`'s special path into its `respond`; migrate the CI doubles behind it; retire `tests/support/scripted_respond_to.py`.
- **Chain U — substrate-ui, paired.** Each substrate card that changes a name substrate-ui imports has its substrate-ui card: remove the `getattr` probe at `harness/fixtures/code/models.py:734` (typed access), move the Responder test doubles onto the one method, update the `.respond` callers; tested in the worktree pair, merged together.

## Done when

The base `Responder` has one method that always returns usage; `MeteredResponder`, `_MeteredSeam`, and the old `respond(prompt)->str` are gone; the CI stand-ins are one `ScriptedResponder`; `grep` finds no `getattr` probe of a responder in either repository; `ci_local.sh 3.14` is green (realmodel included) in substrate and substrate-ui's build-table commands pass; the golden master is byte-identical.
