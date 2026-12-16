# Research acceptance report

Scope: documentary investigation plus isolated diagnostic probes. No product build, UI run, dependency change or release.

Checks:

- `uv run --locked python process/planning/2026-12-14-core-architecture-refactor/evidence/probe.py.txt`: exit 0. Reproduced mixed-event decoding failure, fragment producer rebinding failure and invalid view factory failure. Embedded mypy --strict probe exited 0 while accepting invalid view/termination and confirming correct View[int] correlations.
- `uv run --locked pytest -q tests/kernel/test_typed_topology.py tests/topology/test_builder_equivalence.py tests/kernel/test_to_registration.py`: exit 0, 20 passed in 0.67s.
- Installed `uv run --locked mypy --version`: exit 0, mypy 2.1.0.
- Independent read-only review: execution translation is useful; ProducerShape output is mistyped; producer state is per run, firing bookkeeping is separately instantiated. Integrated into research.
- Document/path validation and `git diff --check`: recorded at close in blackboard.

Narrated audit: read current concepts and code; reproduced explicit counterexamples; retained positive relationships; incorporated independent findings; wrote a complete research edition and staged specification plan. No lifecycle signals were emitted or claimed for this documentation task.

Rubber Duck pass: passing existing tests does not contradict reproduced failures outside their fixtures. Defects are recorded and scoped for follow-up, not declared fixed. Runtime representation is not a second topology. Mutable registration must not be renamed as an immutable plan without redesign. Full repository inventory, final file map and implementation remain pending. No observation claims beyond the listed probes/tests.
