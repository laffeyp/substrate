# Remove partial topology representation — revision card

Status: closed.

Validation: local links resolve; current target omits fragment.py and fragment-repair work; both repositories pass git diff --check. Current research rendered/opened. No new runtime tests. Rubber Duck: caller evidence describes current code, not justification for its abstraction; removal is settled, exact migration remains to specify. Initial rg included a nonexistent top-level examples directory; actual examples are under src, which was included and searched. Documentation/source-inspection only.

Scope: research/plan edition 6; archive edition 5; current pointers and blackboards. Context: Architect removes Fragment/as_fragment; current definition and searched Substrate src/tests plus UI topologies/daemon callers.

Acceptance: Fragment/as_fragment/namespaced-fragment repair removed from target; complete Topology remains composition value; actual caller categories recorded; migration preserves required behavior without renaming partial representation; no fragment.py in candidate target. Historical probe retained as evidence of current code only. Validate links, forbidden-target wording and diffs; render/open. No production changes or new runtime test claims.
