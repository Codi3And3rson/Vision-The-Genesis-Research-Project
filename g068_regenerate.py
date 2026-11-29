"""G-068: regenerate service AND output-source loops, with per-packet gates."""
from pathlib import Path
from collections import Counter
import json
from genesis_kernel import Universe,digest
from g064_recurrence import native_step,canon
from g066_exchange import loop,induced
ROOT=Path(__file__).resolve().parent

def world(n,cut=None,bypass=None):
 u=Universe(capacity=24*n+16,fuel=15*n+10); edges=[]; stages=[]
 def new(s='gamma'):return u.new_agent(s)
 def link(a,p,b,q):edges.append(((a,p),(b,q)))
 def gate():return new(),new()
 core=new();source=new();link(core,1,core,2);link(source,1,source,2)
 for i in range(n):
  t=new('delta');c=new();a,b=gate();y=new('delta');z=new();d,e=gate();rec=new('delta');rc=new();f,g=gate();m=new();k=new('delta');l=new();h=new('delta')
  link(t,1,c,0);link(t,2,a,1);link(c,1,a,0);link(c,2,b,0)
  link(b,1,y,0);link(b,2,f,1)
  link(y,1,z,0);link(y,2,d,1);link(z,1,d,0);link(z,2,e,0)
  link(d,2,l,1);link(e,1,h,1);link(e,2,rec,0)
  # Receipt commutation creates a new source AND a collector gamma.
  # Both collector annihilation and delta cleanup must occur before final gate.
  link(rec,1,rc,0);link(rc,1,f,0);link(rc,2,g,0)
  link(f,2,m,1);link(g,1,k,1)
  stages.append(dict(token=t,collector=c,ready=[a,b],source_token=y,outcollector=z,release=[d,e],receiver=rec,receipt_collector=rc,finish=[f,g],receipt=[m,k],release_record=[l,h]))
 link(core,0,stages[0]['token'],0);link(source,0,stages[0]['ready'][0],2)
 for i in range(n-1):
  link(stages[i]['finish'][1],2,stages[i+1]['token'],0)
  link(stages[i]['receiver'],2,stages[i+1]['ready'][0],2)
 if bypass=='core':
  s=stages[0];p=(s['ready'][1],2);q=(s['finish'][0],1);r=(s['finish'][1],2);t=(stages[1]['token'],0)
  edges=[(a,b) for a,b in edges if frozenset((a,b)) not in {frozenset((p,q)),frozenset((r,t))}];edges.append((p,t))
 if bypass=='release':
  s=stages[0];p=(s['source_token'],2);q=(s['release'][0],1);r=(s['release'][1],2);t=(s['receiver'],0)
  edges=[(a,b) for a,b in edges if frozenset((a,b)) not in {frozenset((p,q)),frozenset((r,t))}];edges.append((p,t))
 for j,(a,b) in enumerate(edges):
  if j!=cut:u.connect(a,b)
 return u,dict(core=core,source=source,stages=stages,edges=edges)

def audit(n,cut=None,bypass=None,limit=100000):
 u,r=world(n,cut,bypass);initial=u.state();original=set(u.agents);memo={};examples={};peak=len(u.agents);steps=set()
 def visit(u,cores,sources,outputs,violations,log):
  nonlocal peak
  peak=max(peak,len(u.agents));vv=set(violations);pairs=u.active_pairs()
  for p in pairs:
   pp=set(p)
   for i,s in enumerate(r['stages']):
    def flag(v):vv.add((i,v))
    if s['token'] in pp:
     if i>=len(cores) or pp!={s['token'],cores[i]} or not loop(u,cores[i]):flag('input_before_core_ready')
     if i and (i>=len(sources) or not loop(u,sources[i]) or u.wires.get((r['stages'][i-1]['receipt'][0],1))!=(r['stages'][i-1]['receipt'][1],1)):flag('input_before_source_ready_or_receipt')
    if pp==set(s['ready']) and (i+1>=len(cores) or not loop(u,cores[i+1]) or s['collector'] in u.agents):flag('readiness_before_cleanup')
    if s['source_token'] in pp:
     if i>=len(sources) or pp!={s['source_token'],sources[i]} or not loop(u,sources[i]) or i+1>=len(cores) or not loop(u,cores[i+1]) or any(a in u.agents for a in s['ready']):flag('source_before_ready')
    if pp==set(s['release']) and (i>=len(outputs) or not loop(u,outputs[i]) or s['outcollector'] in u.agents):flag('release_before_cleanup')
    if s['receiver'] in pp:
     if i>=len(outputs) or pp!={s['receiver'],outputs[i]} or not loop(u,outputs[i]) or any(a in u.agents for a in s['release']):flag('receiver_before_release')
    if pp==set(s['finish']) and (i+1>=len(sources) or not loop(u,sources[i+1]) or i+1>=len(cores) or not loop(u,cores[i+1]) or s['receipt_collector'] in u.agents or s['receiver'] in u.agents):flag('finish_before_both_restored')
  violations=tuple(sorted(vv));key=(digest(u.state()),cores,sources,outputs,violations)
  if key in memo:return memo[key]
  if len(memo)>=limit:return Counter(node_bound=1)
  out=Counter()
  if not pairs:
   steps.add(u.tick);outside=set();good=True
   for s in r['stages']:
    for a,b in (s['receipt'],s['release_record']):
     outside.update((a,b));good &= u.agents.get(a)=='gamma' and u.agents.get(b)=='delta' and u.wires.get((a,1))==(b,1) and all((x,p) not in u.wires for x in (a,b) for p in (0,2))
   rest=set(u.agents)-outside
   good &= len(cores)==len(sources)==n+1 and len(outputs)==n and rest=={cores[-1],sources[-1]} and len(rest)==2 and not(rest&original) and all(loop(u,a) and (a,0) not in u.wires for a in rest)
   target=Universe();
   for _ in range(2):a=target.new_agent('gamma');target.connect((a,1),(a,2))
   good &= canon(induced(u,rest))==canon(target)
   label='strict' if good and not violations else 'terminal_only' if good else 'terminal_reject'
   out[label]=1;examples.setdefault(label,dict(trace=log,terminal=u.state(),violations=violations,cores=cores,sources=sources,outputs=outputs))
  elif not u.fuel:out['fuel_bound']=1
  else:
   for p in pairs:
    if {u.agents[a] for a in p}=={'gamma','delta'} and len(u.agents)+2>u.capacity:out['capacity_bound']+=1;continue
    cc=list(cores);ss=list(sources);oo=list(outputs);pp=set(p)
    if {u.agents[a] for a in p}=={'gamma','delta'}:
     for i,s in enumerate(r['stages']):
      if s['token'] in pp:cc.append(u.next_id+3)
      if s['source_token'] in pp:oo.append(u.next_id+3)
      if s['receiver'] in pp:ss.append(u.next_id+3)
    v=Universe.from_state(u.state());ev=native_step(v,p);after=set(violations)
    for i,s in enumerate(r['stages']):
     if pp==set(s['finish']):
      if i+1>=len(cc) or i+1>=len(ss):after.add((i,'missing_restored_module'))
      else:
       a,b=cc[i+1],ss[i+1]
       expected_core=(r['stages'][i+1]['token'],0) if i+1<n else None
       expected_source=(r['stages'][i+1]['ready'][0],2) if i+1<n else None
       if a==b or a in original or b in original or not loop(v,a) or not loop(v,b) or v.wires.get((a,0))!=expected_core or v.wires.get((b,0))!=expected_source:after.add((i,'bad_restored_module_boundary'))
       if v.wires.get((s['receipt'][0],1))!=(s['receipt'][1],1):after.add((i,'missing_receipt_at_boundary'))
    out.update(visit(v,tuple(cc),tuple(ss),tuple(oo),tuple(sorted(after)),log+[ev]))
  memo[key]=out;return out
 counts=visit(u,(r['core'],),(r['source'],),(),(),[])
 return dict(n=n,cut=cut,bypass=bypass,initial=initial,roles=r,counts=dict(counts),states=len(memo),peak=peak,steps=sorted(steps),examples=examples)

def experiment():
 data=dict(baseline=[audit(n) for n in (1,2,3,4,8,16)],cuts=[audit(2,cut=i) for i in range(len(world(2)[1]['edges']))],bypasses=[audit(2,bypass=b) for b in ('core','release')])
 (ROOT/'g068_results.json').write_text(json.dumps(data,indent=2)+'\n')
 for x in data['baseline']+data['bypasses']:print(x['n'],x['bypass'],x['counts'],x['states'],x['peak'],x['steps'])
 print('cuts',len(data['cuts']),sum((Counter(a['counts']) for a in data['cuts']),Counter()))
if __name__=='__main__':experiment()
