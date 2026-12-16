"""Validate target JSON Schema shapes only; no runtime or x-* relation compliance claim."""
from pathlib import Path
import copy
import json
from jsonschema import Draft202012Validator

base = Path(__file__).resolve().parent
schema = json.loads((base / 'LIFECYCLE-DATA-SCHEMAS-r3.json').read_text())
Draft202012Validator.check_schema(schema)
defs = schema['$defs']
validators = {n: Draft202012Validator({'$ref': '#/$defs/' + n, '$defs': defs}) for n in defs}
h = 'sha256:' + 'a' * 64
ref = {'kind': 'input', 'instance': 'i1', 'parent': None}
blob = {'$blob': h, 'bytes': 20}
manifest = {'producer_kinds': [{'kind': 'input', 'schema_version': 1, 'schemas': {'Message': {'type': 'object'}}, 'deterministic': True, 'fingerprint': {'qualname': 'test.input', 'author_version': None}}], 'triggers': [], 'routes': [], 'views': [], 'predicates': [], 'slots': [], 'policies': ['finish'], 'initial_producers': ['input']}
config = {'fsync': 'Interval', 'fsync_interval_ms': 100, 'admission': 1, 'budget_us': 100, 'hysteresis_k': 3, 'replay_ceiling': '3a', 'vocab_version': '0.9', 'blob_threshold_bytes': 65536, 'poll_interval_ms': 10, 'watchdog_seconds': None}
fired = {'trigger_id': '__initial__', 'firing_key': '__initial__', 'factory': 'input', 'instance': 'i1', 'input_sha256': h, 'resolved_input': None}
primary = {
 'RunStarted': {'run_id': 'r1', 'topology': manifest, 'baseline': {}, 'config': config},
 'TriggerFired': fired,
 'InputBuildFailed': {'trigger_id': 't1', 'firing_key': None, 'error': 'InputTypeError: invalid'},
 'ProducerStarted': {'producer': ref},
 'ProducerEmittedInvalidEvent': {'producer': ref, 'reason': 'schema_violation', 'raw_payload': '<unrepresentable>'},
 'ProducerCompleted': {'producer': ref},
 'ProducerFailed': {'producer': ref, 'error': 'TimeoutError'},
 'ProducerCancelled': {'producer': ref, 'cause': 'policy', 'caller': 'finish'},
 'InjectionApplied': {'route_id': 'r1', 'target_input_slot': 's1', 'message_sha256': h, 'instance': 'i1', 'input_sha256': h, 'source_seq': 2},
 'PredicateQuarantined': {'predicate_id': 'p1', 'trigger_id': 't1', 'reason': 'exception', 'measured_us': 0, 'k': 3, 'error': 'ValueError'},
 'TerminationMatched': {'policy': 'pause', 'decision': 'pause-await-input', 'resume_condition': {'producer': 'input', 'kind': 'Message'}},
 'RunFinalised': {},
}
cases=[]
def add(name, value, valid, note): cases.append({'schema': name, 'value': copy.deepcopy(value), 'valid': valid, 'case': note})
def altered(name, key, value, note):
 x=copy.deepcopy(primary[name]);x[key]=value;add(name,x,False,note)
for n,v in primary.items():
 add(n,v,True,n+' valid primary branch')
 x=copy.deepcopy(v);x['unexpected_field']=True;add(n,x,False,n+' rejects extras')
 env={'seq':0,'kind':'substrate.'+n,'schema':'substrate.'+n+'@2','producer':None,'t':1.0,'payload':v,'crc':'0123abcd'}
 add('LifecycleEventEncoding',env,True,n+' @2 encoded event')
 x=copy.deepcopy(env);x['schema']='substrate.'+n+'@1';add('LifecycleEventEncoding',x,False,n+' @1 rejected by target writer schema')
 # Outer blob is a shape-only case. Hash/hydration existence is not asserted.
 x=copy.deepcopy(env);x['payload']=blob;add('LifecycleEventEncoding',x,True,n+' outer blob shape')
for name,key in [('RunStarted','run_id'),('TriggerFired','input_sha256'),('InputBuildFailed','error'),('ProducerStarted','producer'),('ProducerEmittedInvalidEvent','reason'),('ProducerCompleted','producer'),('ProducerFailed','error'),('ProducerCancelled','producer'),('InjectionApplied','instance'),('PredicateQuarantined','predicate_id'),('TerminationMatched','resume_condition')]:
 x=copy.deepcopy(primary[name]);del x[key];add(name,x,False,name+' rejects missing '+key)
x=copy.deepcopy(fired);del x['resolved_input'];x['input_blob']=blob;add('TriggerFired',x,True,'blob input branch')
altered('TriggerFired','input_blob',blob,'both input forms rejected')
altered('TriggerFired','input_sha256','bad','bad hash rejected')
add('InputBuildFailed',{'route_id':'r','firing_key':None,'error':'ValueError'},True,'route failure branch')
altered('InputBuildFailed','route_id','r','both failure scopes rejected')
add('InputBuildFailed',{'route_id':'r','firing_key':'not-null','error':'ValueError'},False,'route firing key must be null')
for reason in ['unknown_kind','non_canonical_value']:
 x=copy.deepcopy(primary['ProducerEmittedInvalidEvent']);x['reason']=reason;x['raw_payload']={'bad':'nan'};add('ProducerEmittedInvalidEvent',x,True,reason+' diagnostic branch')
altered('ProducerEmittedInvalidEvent','reason','other','unknown invalid reason rejected')
for axis,extra in [('wall_seconds',{'limit':1.2}),('event_counts',{'limit':0,'kind':'Message'})]:
 x={'producer':ref,'error':'budget_exceeded','budget_exceeded':dict(axis=axis,reason='cap',**extra)};add('ProducerFailed',x,True,axis+' budget branch')
 bad=copy.deepcopy(x);bad['budget_exceeded']['limit']=-1;add('ProducerFailed',bad,False,axis+' negative limit rejected')
 bad=copy.deepcopy(x);bad['error']='TimeoutError';add('ProducerFailed',bad,False,axis+' error marker mismatch rejected')
add('ProducerFailed',{'producer':ref,'error':'budget_exceeded'},True,'ordinary error string alone not budget discriminator')
add('ProducerFailed',{'producer':ref,'error':'InnerFailure','inner_run_id':'inner'},True,'embedded failure branch')
altered('ProducerFailed','inner_run_id',None,'null embedded id rejected')
add('ProducerCancelled',{'producer':ref},True,'unannotated cancellation branch')
add('ProducerCancelled',{'producer':ref,'cause':'application-specific'},True,'open cause string accepted')
add('ProducerCancelled',{'producer':ref,'caller':'tool'},False,'caller without cause rejected')
altered('ProducerCancelled','caller',None,'null caller rejected')
altered('InjectionApplied','source_seq',True,'bool sequence rejected')
x=copy.deepcopy(primary['PredicateQuarantined']);del x['error'];x.update(reason='budget',measured_us=101.5);add('PredicateQuarantined',x,True,'budget quarantine branch')
bad=copy.deepcopy(x);bad['error']='x';add('PredicateQuarantined',bad,False,'budget quarantine error extra rejected')
altered('PredicateQuarantined','measured_us',1.0,'exception not-measured sentinel exact')
altered('PredicateQuarantined','k',False,'boolean hysteresis rejected')
for decision in ['finalise-run','cancel-others','let-finish']:
 add('TerminationMatched',{'policy':'p','decision':decision},True,'run decision '+decision)
for decision in ['cancel-others','let-finish']:
 add('TerminationMatched',{'policy':'p','decision':decision,'scope':'input','subtree':False},True,'scoped decision '+decision)
add('TerminationMatched',{'policy':'p','decision':'continue'},False,'continue is return but not emitted matched fact')
add('TerminationMatched',{'policy':'p','decision':'finalise-run','scope':'input','subtree':False},False,'scoped finalise rejected')
altered('TerminationMatched','resume_condition',None,'null pause condition rejected')
altered('TerminationMatched','resume_condition',{'producer':'input','kind':'substrate.ProducerStarted'},'reserved application input kind rejected')
for v in [{'finalisation_payload':False},{'finalisation_payload':{'result':1}}, {'finalisation_payload_dropped':'ValueError'}, {'reason':'view_failure','view':'v','seq':1,'error':'ValueError'}, {'reason':'kernel_error','error':'ValueError'}, {'reason':'stuck_quiescent','policy':'p','error':'RunStuckQuiescent'}]:add('RunFinalised',v,True,'finalisation variant '+str(v))
for v in [{'finalisation_payload':None},{'finalisation_payload':1,'finalisation_payload_dropped':'bad'},{'reason':'view_failure','view':'v','error':'oops'},{'reason':'kernel_error','view':'v','error':'oops'},{'reason':'stuck_quiescent','error':'oops'}]:add('RunFinalised',v,False,'invalid finalisation mix/missing '+str(v))
add('RunConfig',config,True,'effective interval config')
for key,val in [('admission',0),('hysteresis_k',True),('budget_us',0),('replay_ceiling','3b'),('watchdog_seconds',0)]:
 x=copy.deepcopy(config);x[key]=val;add('RunConfig',x,False,'bad config '+key)
x=copy.deepcopy(config);del x['fsync_interval_ms'];add('RunConfig',x,False,'Interval duration required')
x=copy.deepcopy(config);x['fsync']='Always';add('RunConfig',x,False,'Interval duration forbidden for Always')
del x['fsync_interval_ms'];add('RunConfig',x,True,'Always config')
tr={'id':'t','subscription':['Message'],'firing_policy':'Once','starts':'input','predicate':'p','cooldown':{'basis':'logical','appends':0}}
add('TriggerManifest',tr,True,'logical trigger manifest')
for ident in ['__initial__','__resume__']:
 x=copy.deepcopy(tr);x['id']=ident;add('TriggerManifest',x,False,'root id reserved '+ident)
x=copy.deepcopy(tr);x['cooldown']={'basis':'wall-clock','seconds':1};add('TriggerManifest',x,False,'WallClock executable target rejected')
add('WallClockCooldown',{'basis':'wall-clock','seconds':1},True,'historical descriptor remains recognizable')
x=copy.deepcopy(config);x['vocab_version']='0.8';add('RunConfig',x,False,'new records cannot claim old vocabulary')
x=copy.deepcopy(manifest);x['exports']={};add('TopologyManifest',x,False,'ambiguous topology export aggregate removed')
x=copy.deepcopy(manifest['producer_kinds'][0]);x['export_map']={'Inner':'Message'};add('ProducerKindManifest',x,True,'declared nested export map shape')
x['export_map']={};add('ProducerKindManifest',x,False,'empty nested export mapping rejected')
x={'seq':0,'kind':'substrate.RunFinalised','schema':'substrate.RunFinalised@2','producer':None,'t':1,'payload':{},'crc':'0123ABCD'};add('LifecycleEventEncoding',x,False,'target CRC lowercase')
# An encoding must describe a complete Event; a checksum alone is not shape proof.
encoded_event={'seq':0,'kind':'substrate.RunFinalised','schema':'substrate.RunFinalised@2','producer':None,'t':1.0,'payload':{},'crc':'0123abcd'}
for field in encoded_event:
 x=copy.deepcopy(encoded_event);del x[field];add('LifecycleEventEncoding',x,False,'encoded Event missing '+field)
x=copy.deepcopy(encoded_event);x['unrelated']=1;add('LifecycleEventEncoding',x,False,'encoded Event rejects extra metadata')
results=[]
for case in cases:
 errors=list(validators[case['schema']].iter_errors(case['value']))
 actual=not errors
 results.append({'case':case['case'],'schema':case['schema'],'expected_valid':case['valid'],'actual_valid':actual,'passed':actual==case['valid']})
failed=[r for r in results if not r['passed']]
(base/'SCHEMA-EXAMPLES.json').write_text(json.dumps(cases,indent=2)+'\n')
report={'meta_schema_valid':True,'cases':len(cases),'passed':len(cases)-len(failed),'failed':failed,'scope':'JSON Schema shape validation only. x-relations, canonical Python boundary, safe diagnostic execution, blob content existence, provenance, ordering and live behavior NOT tested by this script.','results':results}
(base/'SCHEMA-VALIDATION.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='results'},indent=2))
assert not failed
