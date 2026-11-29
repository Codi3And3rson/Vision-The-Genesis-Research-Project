"""Independent audit of matched roots, causal traces, and survey normal forms."""
import collections,itertools,json
from pathlib import Path
from g152_demo import replay
from g152_cascade import with_matching,transform
from g151_turnover import load,normalize,retire,sub
from g144_conditional import install,MATCHES
from g145_rendezvous import native
from g143_guard import clone,same,wires
from g134_demo import mapped

def survey_audit():
 data=load('g144_branches.json');survey=load('g152_survey.json');stats=collections.Counter();rows=[]
 for r in survey['rows']:
  rr=[]
  for b in r['branches']:
   p=with_matching(r['state'],r['order'],b['branch']);z=b['certificate'];q=clone(p)
   for pair in z['prefix']:q.rewrite(*pair);stats['bare_native_steps']+=1
   if z['status']=='growth':
    n=len(q.agents)
    for pair in z['pump']:assert q.rewrite(*pair)=='gamma-delta';stats['bare_native_steps']+=1
    assert len(q.agents)==n+16
   elif z['status']=='terminal':assert not q.active_pairs() and len(q.agents)==z['terminal_population']
   elif z['status']=='bounded':
    assert same(q,clone(z['entry']));old=clone(q)
    for pair in z['trace']:q.rewrite(*pair);stats['bare_native_steps']+=1
    assert mapped(old,q,{int(a):c for a,c in z['mapping'].items()})
   else:raise AssertionError(z['status'])
   stats['bare_'+z['status']]+=1
   u,mp,rs,pp,rp,g,idx=install(p,r['order'],data);retire(u,rs,1);v,_=native(u,set(pp+rp));p=sub(v,set(v.agents)-{a for a,s in data['resource']['agents']});a=normalize(p,152+idx,512);assert a['empty']==b['normalizes'];stats['retirement_native_steps']+=len(a['trace'])
   status='empty' if a['empty'] else 'residue' if not clone(a['terminal']).active_pairs() else 'budget';stats['retirement_'+status]+=1
   if a['empty']:
    c=normalize(p,152900+len(rows)*3+idx,2048);assert c['empty'] and c['hist']==a['hist'];stats['alternate_native_steps']+=len(c['trace']);stats['alternate_empty']+=1
   rr.append(dict(branch=idx,status=status,native_steps=len(a['trace']),bare=z['status'],terminal_population=len(a['terminal']['agents'])))
  rows.append(dict(parent=r['parent'],frontier=r['frontier'],branches=rr))
 return dict(stats=dict(stats),rows=rows)

def main():
 rows=load('g152_cascade.json')['rows'];out=[];groups=collections.defaultdict(list)
 for i,r in enumerate(rows):
  for t in r['trials']:out.append(replay(r,t))
  if r['kind'].startswith('matched_'):groups[r['kind'],len(r['stages'])].append(r)
  for k,s in enumerate(r['stages']):assert transform(r['branches'][k],s['perm'])==r['branches'][k+1]
  print('replay',i+1,flush=True)
 comparisons=0
 for k,g in groups.items():
  assert len(g)==3 and {r['branches'][0] for r in g}=={0,1,2} and {r['branches'][-1] for r in g}=={0,1,2}
  for a,b in itertools.combinations(g,2):
   u=clone(a['root']);v=clone(b['root']);assert u.agents==v.agents;aa=set(a['stages'][0]['ordered_taps']);assert aa==set(b['stages'][0]['ordered_taps']);change=set(wires(u))^set(wires(v));assert len(change)==4 and all(x[0] in aa and y[0] in aa and x[1]==y[1]==0 for x,y in change);comparisons+=1
 s=survey_audit();res=dict(trials=out,matched_root_comparisons=comparisons,survey=s,native_completion_checks=sum(x['native_completion_checks'] for x in out));Path('g152_verify.json').write_text(json.dumps(res,indent=2)+'\n');print('verified',len(out),comparisons,res['native_completion_checks'],s['stats'],flush=True)
if __name__=='__main__':main()
