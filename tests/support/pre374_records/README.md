# Frozen pre-stage-5 conversation records (card 374)

Verbatim copies of the five conversation-engine `ci_mode` records as committed before the stage-5
topology conversion (sprint 374): `debate`, `prisoners_dilemma`, `intel_asymmetry`,
`natural_conversation`, and `natural_conversation_bare`. They are the "old" side of the conversion
equivalence guard (`tests/test_conversation_declared_374.py`): the shipped `Topology` declaration's
fresh run equals each of these under its committed old->new derived-name map
(`tests/golden/name_map_*_374.json`). Do not edit — their purpose is to stay byte-for-byte the
pre-conversion output. The live committed records under `src/substrate/topologies/*/records/` were
regenerated from the declarations at the same sprint and are guarded by the golden master.
