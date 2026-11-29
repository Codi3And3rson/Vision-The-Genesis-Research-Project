"""Native retirement coupled to the inherited three-way resource selector."""
import json,random,itertools,collections
from pathlib import Path
from g143_guard import clone,wires,components,cut,same
from g144_conditional import install,MATCHES,matching,present,contract
ROOT=Path(__file__).resolve().parent
def load(name):return json.loads((ROOT/name).read_text())
def sub(u,ids):
 v=clone(u);v.agents={a:s for a,s in u.agents.items() if a in ids};v.wires={a:b for a,b in u.wires.items() if a[0] in ids and b[0] in ids};v.validate();return v
def retire(u,rs,split):
 for i,j in ((0,1),(2,3)):cut(u,(rs[i][1],2),(rs[j][1],2))
 eps=[]
 for i,rr in enumerate(rs):
  r=rr[1];e=u.new_agent('epsilon');eps.append(e)
  if i<split:u.connect((r,2),(e,0))
  else:
   a=u.wires.get((r,1))
   if a:cut(u,(r,1),a);u.connect((r,2),a)
   u.connect((r,1),(e,0))
 u.validate();return eps
def normalize(u,seed,limit=4096):
 v=clone(u);rng=random.Random(seed);trace=[];hist=collections.Counter();peak=len(v.agents)
 while v.active_pairs() and len(trace)<limit:
  q=rng.choice(v.active_pairs());hist[v.rewrite(*q)]+=1;trace.append(q);peak=max(peak,len(v.agents))
 return dict(trace=trace,hist=dict(hist),peak=peak,terminal=v.state(),empty=not v.agents)
def advance(u,q,ids):
 n=u.next_id;rule=u.rewrite(*q);ids.difference_update(q);ids.update(range(n,u.next_id));return rule
def trial(root,taps,relays,reference,rids,retirement,resource_bound,parent_bound,seed,retire_expected,steps_after=96):
 u=clone(root);v=clone(reference);pending=set(map(tuple,taps+relays));rids=set(rids);pids=set(v.agents)-rids;hist=collections.Counter();rng=random.Random(seed);peak=len(u.agents);trace=[];first_erase=complete=extinct=eps_gone_at=None;regular_resource=precomplete_erase=survival_steps=0
 pb=len(pids)+2*retirement['hist'].get('gamma-delta',0) if retire_expected else parent_bound+4;bound=pb+resource_bound+12
 for j in range(4096):
  opts=u.active_pairs();assert opts
  q=rng.choice(opts);n=u.next_id;rule=u.rewrite(*q);trace.append(q)
  if q in pending:
   assert rule=='delta-delta';pending.remove(q)
   if not pending:complete=j+1
  else:
   assert q in v.active_pairs();v.next_id=n
   if set(q)<=pids:
    assert advance(v,q,pids)==rule;hist[rule]+=1
    if 'epsilon' in rule and rule!='epsilon-epsilon':
     if first_erase is None:first_erase=j+1
     if pending:precomplete_erase+=1
   else:
    assert set(q)<=rids;assert advance(v,q,rids)==rule;regular_resource+=1
   if not pids and extinct is None:extinct=j+1
   if eps_gone_at is None and not any(v.agents[a]=='epsilon' for a in pids):eps_gone_at=j+1
  assert same(contract(u,pending),v)
  assert len(u.agents)==len(v.agents)+2*len(pending)
  assert len(pids)<=pb and len(rids)<=resource_bound and len(u.agents)<=bound
  assert all((a[0] in pids)==(b[0] in pids) for a,b in wires(v));peak=max(peak,len(u.agents))
  if complete is not None and (extinct is not None if retire_expected else eps_gone_at is not None):
   survival_steps+=1
   if survival_steps>=steps_after:break
 else:raise AssertionError('run limit')
 assert not pending and same(u,v)
 if retire_expected:assert not pids and hist==retirement['hist']
 else:assert pids and not any(v.agents[a]=='epsilon' for a in pids)
 return dict(seed=seed,trace=trace,output=u.state(),projection_checks=len(trace),peak=peak,bound=bound,parent_bound=pb,complete=complete,extinct=extinct,first_erase=first_erase,precomplete_erase=precomplete_erase,resource_steps=regular_resource,parent_hist=dict(hist),epsilon_clear=eps_gone_at,final_resource_ids=sorted(rids),final_parent_ids=sorted(pids))
def build(c,parent,order,data,split,seed,trials=2):
 u,mp,rs,pp,rp,g,idx=install(parent,order,data);eps=retire(u,rs,split);rids={a for a,s in data['resource']['agents']};ref=contract(u,set(pp+rp));r=sub(ref,rids);assert same(r,clone(data['branches'][idx]['initial']))
 p=sub(ref,set(ref.agents)-rids);cross=sum((i<split)!=(j<split) for i,j in MATCHES[idx]);retire_expected=cross>0
 assert len(components(u))==1
 retire_ref=normalize(p,seed) if retire_expected else None
 if retire_expected:assert retire_ref['empty']
 else:
  v=clone(parent)
  for i,j in MATCHES[idx]:v.rewrite(*sorted((order[i],order[j])))
  assert {mp[a]:s for a,s in v.agents.items()}=={a:s for a,s in p.agents.items() if s!='epsilon'}
  assert {(mp[a],i):(mp[b],j) for (a,i),(b,j) in v.wires.items()}=={a:b for a,b in p.wires.items() if p.agents[a[0]]!='epsilon' and p.agents[b[0]]!='epsilon'}
  assert all(p.agents[p.wires[e,0][0]]=='epsilon' for e in eps)
 ts=[trial(u,pp,rp,ref,rids,retire_ref,data['branches'][idx]['root_bound'],c['maximum'],seed+1+i,retire_expected) for i in range(trials)]
 return dict(parent=c['id'],branch=idx,split=split,order=order,cross_pairs=cross,root=u.state(),projection=ref.state(),parent_projection=p.state(),resource_ids=sorted(rids),taps=pp,relay_pairs=rp,retirement=retire_ref,resource_bound=data['branches'][idx]['root_bound'],resource_recurrent_ceiling=data['branches'][idx]['recurrent_maximum'],trials=ts)
def main():
 cores=load('g136_cores.json')['rows'];data=load('g144_branches.json');rows=[]
 for c in cores:
  u=clone(c['min_state']);rng=random.Random(151);samples=[]
  for j in range(200):
   if present(u) and len(samples)<8 and (not samples or j-samples[-1][0]>=8):samples.append((j,u.state(),present(u)[0]))
   u.rewrite(*rng.choice(u.active_pairs()))
  assert len(samples)==8
  for ix,(j,st,qs) in enumerate(samples):
   p=clone(st)
   for b in range(3):
    o=next(x for x in itertools.permutations(qs) if matching(p,x)==MATCHES[b]);seed=151000+len(rows)*13
    for split in (1,2) if ix<2 else (1,):
     row=build(c,p,o,data,split,seed);row['frontier']=j;rows.append(row)
  print(c['id'],len(rows),flush=True)
 (ROOT/'g151_turnover.json').write_text(json.dumps(dict(rows=rows),indent=2)+'\n')
 print('rows',len(rows),'trials',sum(len(r['trials']) for r in rows),flush=True)
if __name__=='__main__':main()
