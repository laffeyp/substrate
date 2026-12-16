from pathlib import Path
import ast,csv,json,re
base=Path(__file__).resolve().parent.parent
folder=base/'implementation-r3'
def read(path):
 with path.open() as f:return list(csv.DictReader(f,delimiter='\t'))
def write(path,rows,fields=None):
 with path.open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rows[0]),delimiter='\t');w.writeheader();w.writerows(rows)
def owner(path,current=''):
 if not path:return 'CR-040' if current.endswith('runtime/external_event.py') else 'CR-070'
 if path.startswith('docs/'):return 'CR-091'
 if path.startswith('process/signals/'):return 'CR-021'
 if path.startswith('process/'):return 'CR-082'
 if path.startswith('tests/core/history/'):return 'CR-081'
 if path in ['tests/core/test_public_types.py','tests/core/test_architecture.py'] or path.startswith('tests/core/type_cases/'):return 'CR-082'
 if path.startswith('tests/'):return 'CR-080'
 if path.endswith('__init__.py'):return 'CR-070'
 short=path.removeprefix('src/substrate/')
 if short in ['event/lifecycle.py','event/manifest.py','event/lifecycle-v2.schema.json']:return 'CR-021'
 if short in ['event/event.py','event/subscription.py','event/schema.py']:return 'CR-020'
 if short.startswith(('event/','errors/')):return 'CR-010'
 if short in ['bus/history/history.py','bus/history/manifest.py','bus/history/restoration.py']:return 'CR-040'
 if short.startswith('bus/history/'):return 'CR-010'
 if short.startswith('bus/'):return 'CR-040'
 for prefix,sprint in [('producer/','CR-030'),('view/','CR-031'),('predicate/','CR-031'),('trigger/','CR-032'),('route/','CR-032'),('termination/','CR-042'),('topology/','CR-050'),('runtime/','CR-060')]:
  if short.startswith(prefix):return sprint
 raise ValueError(path)
rows=read(base/'final-state-r3/FILE-STATE.tsv')
operations=[];scope=[]
for row in rows:
 sprint=owner(row['target_path'],row['current_path']) if row['scope']=='core' else ''
 operations.append(dict(row,method=row['action'],primary_sprint=sprint,whole_commit_revert='none',preservation='Retain tested algorithms and historical bytes; implement the explicit edition-3 model/schema corrections. Planning-time hashes are refreshed at execution freeze.'))
 if sprint:scope.append(dict(sprint=sprint,repository=row['repository'],current_path=row['current_path'],target_repository=row['target_repository'],target_path=row['target_path'],role='write/delete exact listed path'))
write(folder/'FILE-OPERATIONS.tsv',operations);write(folder/'SPRINT-SCOPE.tsv',scope)
sprints=read(folder/'SPRINTS.tsv')
write(folder/'CHECKPOINTS.tsv',[dict(checkpoint='CR-070',target_repository=r['target_repository'],target_path=r['target_path'],pending_owner=r['sprint'],exemption='Only later test/verification/docs work; every core implementation file required at CR-070.') for r in scope if r['sprint'] in {'CR-080','CR-081','CR-082','CR-091'} and r['target_path']])
api=(base/'final-state-r3/API.py.txt').read_text();lines=api.splitlines();owners={};home=None
for n,line in enumerate(lines,1):
 if line.startswith('# owner: '):home='src/substrate/'+line.removeprefix('# owner: ')
 owners[n]=home
nodes=[]
for node in ast.parse(api).body:
 if isinstance(node,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef,ast.TypeAlias,ast.AnnAssign)):
  home=owners[node.lineno]
  if home:
   start=min([node.lineno]+[d.lineno for d in getattr(node,'decorator_list',[])])
   nodes.append((home,getattr(node,'name','value'),'\n'.join(lines[start-1:node.end_lineno])))
contracts={
'CR-010':'Persisted history belongs to Bus. Moving encoding/event encoding/recovery does not create a second append authority. Historical records and fixtures are immutable. Current source hashes and provenance must remain traceable; no whole-commit rollback is selected. In event/kinds.py set VOCAB_VERSION="0.9" and LIFECYCLE_SCHEMA_VERSION=2; the twelve reserved kind names stay unchanged. Historical @1 decoding remains version-specific.',
'CR-020':'Application schema membership derives from actual declared Producers. Reserved lifecycle facts have their own typed contracts. A selection returns the identical Event with its actual validated payload; heterogeneous collections use behavioral protocols without turning components into names or registration records.',
'CR-021':'The complete owned payload/signature contract is embedded below. Implement conditional validation, not merely Struct field declarations. Every new core lifecycle event uses schema version 2; readers distinguish version 1 historical records. No reinterpretation of old staging-time InjectionApplied as proven input consumption. Version 2 normal RunFinalised may be empty when the recorded policy sequence proves outcome. Pending transport input is not a lifecycle event.',
'CR-030':'Canonical recorded bytes are the source of body input. decode_input(bytes) declares/checks the typed shape; kernel reconstruction from those exact bytes supplies the fresh private body value, preventing cached decoder-object reuse. Reject violation of prescribed JSON/root-Struct shape and mutable alias isolation, without promising recursive immutability. Resources live in construction closures. create_body runs once per execution, body callable is shared across that execution’s invocations. Before-entry cancellation emits Started then Cancelled without entering body, once only. Nested execution uses separate actual inner Bus and ordinary outer Producer outputs, with export backpressure and inner failure provenance.',
'CR-031':'View.value is actual projection state. Trigger and Route contexts reference the same View object and check same-topology membership and active-cycle lifetime. Construction binds without invoking reducers, value factories or Producer factories. Expensive judgments remain Producers; Predicate is the cheap synchronous gate.',
'CR-032':'No awaits or reentrant submission in callback cycle. Input-build-only consumption records the Route/Slot contribution and source sequence once per distinct contribution used in that invocation; no evidence on predicate-only reads or failed build. Prepare the isolated canonical input before correlated TriggerFired/InjectionApplied facts. A failed Route transformation records its located error but does not cancel unrelated reactions. A fatal View failure is handled by Bus. WallClock values can be decoded from historical records but are rejected for execution before mutation.',
'CR-040':'The single writer runs validate → sequence/append → Views → Routes → Trigger evaluation → FIFO controls. Control facts bypass bounded application credits without bypassing typed lifecycle validation. Pending input outside execution creates no history. Restoring history folds recorded facts; it never manufactures Producer provenance. Lifecycle @2 validation and source identity are mandatory. Fatal View failure writes a terminal without recursively invoking that View; failed storage cannot fabricate a terminal. Bus has no Runtime back-reference.',
'CR-042':'Run/scoped policy order, cancellation scope and let-finish behavior are exact contracts, not builder choices. Per-event immutable observations distinguish active and pending work. Exclude only TerminationMatched bookkeeping from policy consultation. Consult each other consequence/cascade event once in sequence order, appending new observations behind captured lower sequences; cancellation is idempotent. Stop consequences suppress new Trigger scheduling and end consultation. Failure dominates lesser outcomes. Normal empty final payload can rely on correlated TerminationMatched. Configuring PAUSE requires a concrete actual input Producer/schema condition.',
'CR-050':'Topology contains all real parts and their relationships; constructor/builder produce the same object shape. No Registry, Registration, Fragment, external event catalog or alternate executable representation. Validate unsupported/foreign/mismatched references before callbacks or IO. Exclusive leases precede activation and release after joined tasks and closed history. Fresh execution resets same components; resume restores Views/history/counters and runs supplied resume roots, never the fresh initial roots.',
'CR-060':'Runtime owns task handles and resource execution mechanics only. ProducerInvocation owns output/budget/lifecycle consequences; Bus owns append/state. cancel-before-start callback is invoked once; active cancellation sets actual invocation reason before delivery. On failed pre-RunStarted activation, cleanup and propagate; after RunStarted, record failed outcome if medium permits. No hidden Runtime-held component constructor, private state mutation or payload forwarding.',
'CR-070':'Every target source must exist and import coherently before the source seal; later test/docs tasks remain explicitly pending. Remove obsolete source and exports, including external admission bypasses. Historical records and source evidence remain preserved. Public root exports reference the actual target components only, with no compatibility aliases.',
'CR-080':'Expected input traces include actual ProducerStarted, schema-valid application Event with non-null real subject, Producer terminal and consequent reactions. Buffered input before live execution produces no Event. Resume roots carry explicit resume provenance and do not rerun old initial Producers. Cases include source schema mismatch, foreign producer, retained input after restart, duplicate/empty resume roots, lease rejection and cleanup. Tests exercise failure branches, not just component construction.',
'CR-081':'Distinguish accepted, appended and fsynced state. Reading an incomplete prefix cannot report success. Existing @1 fixture bytes remain unchanged; new @2 assertions use their own schemas. Historical WallClock configuration remains readable while execution refuses it. Replay 1/2 has no external effects; 3a enforces determinism; 3b explicitly refuses as already deferred.',
'CR-082':'Static probes must reject wrong input, output, slot/view payload and removed API use. They must accept heterogeneous real components and union payload narrowing. Positive/negative checks are separate; a source-stub type check does not prove runtime behavior. Import/AST assertions complement actual identity/trace tests and cannot replace them.',
'CR-090':'Use a fresh temporary install outside checkout/PYTHONPATH, build the staged wheel locally, run finite deterministic topologies through installed public API and read their Bus history. Do not publish or change global CI thresholds. A clean core gate does not assert downstream compatibility.',
'CR-091':'Audit final filesystem, symbols, types, relationships and actual evidence against the frozen target; no sampling-only completion claim. Report exact tested revision and out-of-scope changes. The architecture document describes implemented code, and pending checkpoint proofs must be resolved before core close.',
'CR-001':'Freeze the actual current checkout and dirty/untracked state before implementation. Earlier planning inventory is provenance, not permission to discard user changes. Copy the complete approved planning set into staging explicitly if untracked; confirm the stage uses that revision. No implementation begins from a stale Git-only planning checkout.'}
extras={'CR-030':{'producer/producer.py','producer/invocation.py','event/identity.py'},'CR-031':{'trigger/context.py'},'CR-032':{'producer/producer.py','producer/invocation.py','event/event.py'},'CR-040':{'termination/policy.py'},'CR-042':{'producer/invocation.py'},'CR-050':{'runtime/runtime.py'},'CR-060':{'runtime/runtime.py','topology/topology.py'}}
final=(base/'FINAL-2026-12-14-core-substrate-refactor-r3.md').read_text()
def section(number):
 match=re.search(r'^## '+str(number)+r'\. .*?(?=^## |\Z)',final,re.M|re.S)
 return match.group(0).split('\n',1)[1].strip() if match else ''
def paragraph(prefix):
 match=re.search(r'^'+re.escape(prefix)+r'.*?(?=\n\n|\Z)',final,re.M|re.S)
 if not match: raise ValueError(prefix)
 return match.group(0).strip()
def correction(code):
 return next(line for line in final.splitlines() if line.startswith('- '+code+':'))
def clean(text):
 return text.replace('final-state-r3/API.py.txt','the exact signature contract below').replace('grammar-r3/LIFECYCLE-DATA-SCHEMAS-r3.json','the supplied normative lifecycle schema resource')
materialization="""Opaque schema/vocabulary resource operation: the supervisor stages the approved grammar-r3 resource bundle with this card. Do not read the planning corpus to reconstruct it. Use process/planning/2026-12-14-core-architecture-refactor/grammar-r3/materialize_vocabulary.py with --destination the staging checkout, --staging, --locked-at the actual UTC ISO timestamp ending Z, --locked-by the executing agent identity, --review-reference the approved edition-3 correctness review, and --prior-0.8-sha256 the observed existing0.8 digest. Run --dry-run first. The tool verifies MATERIALIZATION-SOURCES.json, rebases references, writes0.9 grammar/rationale/schema and the identical package schema, and atomically retargets current.json. It refuses the source checkout. Verify old0.8 bytes unchanged, current.json resolves to0.9.json, both schema copies are byte-identical, and the actual sign-off refers to this execution. Resource bytes are copy inputs, not additional model context. Never silently regenerate a failed source digest. The supervisor updates/reviews the resource bundle before redispatch if the approved files changed."""
precise={
 'CR-010':section(12),
 'CR-020':paragraph('Application output schemas')+'\n\n'+section(12),
 'CR-021':section(11)+'\n\n'+materialization,
 'CR-030':paragraph('Fresh startup records')+'\n\n'+paragraph('Event caps count')+'\n\n'+paragraph('Nested execution is'),
 'CR-031':paragraph('Trigger.evaluate owns').split('Route.stage owns')[0],
 'CR-032':paragraph('Trigger.evaluate owns')+'\n\n'+paragraph('Predicate recipes return'),
 'CR-040':'\n\n'.join(correction(c) for c in ['C2','C3','C4','C5','C7'])+'\n\n'+section(6)+'\n\n'+section(9)+'\n\n'+paragraph('Logical cooldown is implemented')+'\n\n'+section(12),
 'CR-042':section(9)+'\n\n'+correction('C4'),
 'CR-050':paragraph('The same Topology and component')+'\n\n'+paragraph('Resume requires Bus')+'\n\n'+paragraph('A resume preserves')+'\n\n'+paragraph('Partial activation failures'),
 'CR-060':paragraph('Partial activation failures')+'\n\n'+paragraph('Fresh startup records')+'\n\n'+paragraph('Logical cooldown is implemented'),
 'CR-080':section(10)+'\n\n'+'\n\n'.join(correction(c) for c in ['C1','C2','C3','C4','C5','C6','C7','C8'])+'\n\nTyped authoring fixture (replace core_target_api import with installed substrate during execution):\n\n```python\n'+(base/'final-state-r3/AUTHORING.py.txt').read_text()+'\n```',
 'CR-081':paragraph('Production lifecycle schemas')+'\n\n'+paragraph('Lifecycle cardinality is bounded')+'\n\n'+section(12),
 'CR-090':'Installed smoke must locate event/lifecycle-v2.schema.json via importlib.resources, compare its bytes to the reviewed schema, and emit RunStarted config.vocab_version=0.9 with lifecycle schema@2. This proves package resource inclusion as well as importability.'
}
defaults={
 'CR-020':'Subscription producer_names defaults to an empty frozenset.',
 'CR-030':'Producer body/create_body/budget/author_version default None; exactly one body source is required. deterministic defaults False and schema_version to1. nested_topology poll_seconds defaults0.005.',
 'CR-031':'View deterministic defaults True. completed producer selector defaults None (all matching ProducerCompleted events).',
 'CR-032':'Trigger cooldown defaults Logical(0); WhileTrue cooldown defaults None, normalized by the Trigger to its explicit logical cooldown. No default WallClock execution.',
 'CR-040':'Exact Bus defaults: persistent=False; fsync=Interval(100 milliseconds); admission=1024; predicate_budget_us=100; hysteresis=3; poll_seconds=0.01; diagnostics=False; blob_threshold_bytes=65536; watchdog_seconds=None. begin_execution name defaults None. Configuration records effective supplied values. Positive watchdog applies only to true sustained quiescence. No guessed limits.',
 'CR-042':'TerminationPolicy resume_condition/finalisation/scope default None; members=(); resumable=True; subtree=False. cancel_all_others and let_finish recipes use scope=None/subtree=False by default.',
 'CR-050':'Topology producer_policies defaults to (); omitted baseline means an owned empty mapping, never mutable shared caller state. begin_execution name defaults None; InitialWork.prepare origin defaults initial, and resume explicitly uses resume.',
 'CR-060':'Runtime.run name defaults None; no event keyword or hidden constructor configuration exists.'
}
for key,value in defaults.items():precise[key]=value+'\n\n'+precise.get(key,'')
for row in sprints:
 sid=row['id'];own=[r for r in scope if r['sprint']==sid]
 entries='\n'.join(f"- `{r['current_path'] or '(new)'}` → `{r['target_path'] or '(remove)'}`" for r in own) or '- Supervisor evidence only; no production writes.'
 declarations=[(home,text) for home,name,text in nodes if owner(home)==sid or home.removeprefix('src/substrate/') in extras.get(sid,set())]
 signature='\n\n## Exact signature contract\n\nThese are the owned and immediate dependency interfaces. Implement them directly; read prior-card source interfaces as working material.\n\n```python\n'+ '\n\n'.join('# owner: '+home.removeprefix('src/substrate/')+'\n'+text for home,text in declarations)+'\n```\n' if declarations else ''
 text=f'''---
id: {sid}
status: specified-not-started
epic: {row['epic']}
owner: {row['builder']}
---

# {row['title']}

Builder context: original `sdd-kit-k2-beta/AGENTS.md` plus this card only. Scoped source and immediate interfaces are working material; the supervisor supplies the staging checkout/interpreter. Missing contract returns a bounded clarification. No downstream adaptation, compatibility aliases, publication, merge or live model calls.

## Prerequisites

{row['prerequisites'] or 'Reviewed edition-3 specification and separately authorized implementation.'}

## Exact task

{row['outcome']}

## Exact files

{entries}

## Component and execution contract

Topology explicitly composes its Bus and actual components. Runtime.run(topology) executes that composition. Bus owns saved history. All application input is actual Producer output; no external/lifecycle disguise or at-rest appending path. Class and builder forms preserve the same actual object relationships. Declared ordering is validate/append, synchronous Views, Routes, Triggers, FIFO controls, policy boundary, then permitted task activation. No task starts after terminal/pause/failure. Unsupported WallClock execution is rejected before resources; no new timer scheduler is in scope.

{contracts[sid]}

{clean(precise.get(sid,''))}

{(base/'grammar-r3/BUILDER-SCHEMA-CONTRACT.md').read_text() if sid == 'CR-021' else ''}

## Signal and artifact contract

Use the existing core lifecycle kinds with the target version-2 schemas. Content-only/pre-integration work reports inspected contracts and prepared source, not invented runtime emissions. Every listed artifact must exist in its specified home; removed paths have no surviving definitions or aliases. Record the exact commands and outputs. Semantic integration proof is pending until the named integration checkpoints; syntax-only success is never runtime success.

## Checks and observation contract

{row['verification']}

Source cards run `uv run --locked python -m compileall -q src/substrate` for syntax once their files are placed. Early cross-component imports may remain incomplete until CR-070; report that fact and do not introduce shims. After CR-070 the core test/typing gates must execute. Behavior evidence uses finite synthetic inputs, exact lifecycle/schema/provenance assertions and observed history. No UI window or paid model is required.

## Done criteria and return

Return changed paths, scope adherence, command exit codes and evidence, exact outstanding checkpoint owner if source is prepared but behavior unproved, and the Rubber Duck disposition. A failed load-bearing assertion is fixed, not relabeled passed. Supervisor grades against this card and the integrated target.
{signature}'''
 (folder/'cards'/f'{sid}.md').write_text(text)
write(folder/'HANDOFF-SIZES.tsv',[dict(id=r['id'],owner=r['builder'],words=str(len((folder/'cards'/f"{r['id']}.md").read_text().split()))) for r in sprints])
(folder/'COVERAGE.json').write_text(json.dumps(dict(sprints=len(sprints),cards=len(sprints),core_operations=len(scope),out_of_scope_files=len(rows)-len(scope),implementation_status='not started'),indent=2)+'\n')
print(json.dumps({'cards':len(sprints),'scope_rows':len(scope),'api_declarations':len(nodes)}))
