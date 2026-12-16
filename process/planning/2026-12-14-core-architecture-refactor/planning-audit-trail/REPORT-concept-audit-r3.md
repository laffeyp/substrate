# Concept-audit correction — edition 3 close

**PASS: corrected specification and builder handoff. Production implementation not started.**

The existing complete plan was audited and revised, not restarted. Frame/envelope concept inflation, pending-emission/Event confusion, invocation/reference conflation, sealed-input wording, Run framing, Fingerprint overclaim and shallow/deep immutability confusion are corrected throughout grammar, exact API, file/symbol map and owning cards. Real state/interface distinctions remain explicitly classified. The Bus owns one history facade; its codec processes encoded Events.

Independent review required explicit history constructors/defaults, strict canonical-byte equality, safe handling of application data shaped like a blob reference, and exact nonrecoverable semantic-error classification. Those corrections are integrated in FINAL §12 and cards CR-010/020/040/081; grammar/schema contract is integrated in CR-021. No separate findings list is required to execute a card.

## Evidence

Inventory exit0:62 current core sources/342 declarations,153 target files/341 target declarations. Card verifier exit0:17 cards/160 scope rows/129 owned API declarations checked verbatim. Static typing: positive success, negative exactly8 expected errors including dictionary history append and removed from_envelope. Schema meta-validation and145/145 cases pass. Ten temporary materialization checks pass. Current Markdown links and frozen resource hashes check; repository whitespace checks pass. See ../implementation-r3/VALIDATION.json and its evidence references.

## Signal contract and Rubber Duck Pass

This documentation task narrates required versus observed contracts; it emits no production lifecycle facts. The twelve lifecycle kinds retain their names and planned@2 meanings. Schema checks demonstrate shape acceptance/rejection, not live Producer execution or persistence. Correct categories and storage responsibilities are now stated directly. Review exposed encoding/recovery cases that consistent naming alone would not catch, and those became explicit contracts/tests. The full runtime witness remains the implementation cards' obligation.

The canonical index selects r3 and prior editions remain preserved. No production source, vocabulary pointer, package, commit or merge changed. Next execution follows the existing17-card dependency sequence; builders receive primary kit AGENTS plus one card.
