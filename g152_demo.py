"""Independent native replay for the finite G-152 cascade (standard library only)."""
import json,collections,itertools
from pathlib import Path
from g143_guard import clone,same,wires
from g151_turnover import load,sub
from g151_demo import normal_replay
from g145_rendezvous import native
from g144_conditional import MATCHES

def replay(row,t,interval=32):
 u=clone(row['root']);v=clone(row['projection']);stages=row['stages'];pending={tuple(q) for s in stages for q in s['taps']+s['relays']};p0=set(pending);deps={tuple(q):{tuple(p) for p in ps} for q,ps in row['dependencies']};times={};groups=[set(s['parent_ids']) for s in stages]+[set(row['resource_ids'])];owner={a:i for i,g in enumerate(groups) for a in g};hist=[collections.Counter() for g in groups];checks=0;peak=len(u.agents);extinct=[None]*len(stages);completed=[None]*len(stages);first_tap=[None]*len(stages);first_erase=[None]*len(stages);before=[0]*len(stages);finish=None;stageof={tuple(q):i for i,s in enumerate(stages) for q in s['taps']+s['relays']};tapset={tuple(q) for s in stages for q in s['taps']};overlap=0
 # Independently inspect the direct wire dependencies, without strand contraction.
 for q in sorted(pending):
  a,b=q;x,y=u.wires[a,0],u.wires[b,0]
  if (x,y)==((b,0),(a,0)):assert deps[q]==set()
  else:
   assert x[1]==y[1] and x[1] in (1,2)
   assert deps[q]=={tuple(sorted((x[0],y[0])))}
 assert same(native(u,pending)[0],v)
 for j,q in enumerate(t['trace'],1):
  q=tuple(q);assert q in u.active_pairs();n=u.next_id;rule=u.rewrite(*q)
  if q in pending:
   assert rule=='delta-delta' and deps[q]<=times.keys();pending.remove(q);times[q]=j;i=stageof[q]
   if q in tapset and first_tap[i] is None:first_tap[i]=j
   if not any(stageof[p]==i for p in pending):completed[i]=j
  else:
   i=owner[q[0]];assert owner[q[1]]==i;v.next_id=n;assert q in v.active_pairs();assert v.rewrite(*q)==rule;hist[i][rule]+=1
   for a in q:del owner[a];groups[i].remove(a)
   for a in range(n,u.next_id):owner[a]=i;groups[i].add(a)
   if i<len(stages):
    if first_tap[i] is None:before[i]+=1
    if rule in ('gamma-epsilon','delta-epsilon') and first_erase[i] is None:first_erase[i]=j
    if not groups[i] and extinct[i] is None:extinct[i]=j
   elif pending:overlap+=1
  assert len(u.agents)<=row['bound'];peak=max(peak,len(u.agents));assert len(groups[-1])<=row['resource_bound'] and all(len(g)<=s['bound'] for g,s in zip(groups,stages))
  if j%interval==0 or q in p0 or j==len(t['trace']):assert same(native(u,pending)[0],v);checks+=1
  if not pending and not any(groups[:-1]) and finish is None:finish=j
 assert not pending and not any(groups[:-1]);assert same(u,v) and same(u,clone(t['output']));assert peak==t['peak'] and extinct==t['extinction'] and completed==t['completion'] and first_tap==t['first_tap'] and first_erase==t['first_erasure'] and before==t['ordinary_before_first'] and finish==t['finish']
 assert sorted(groups[-1])==t['final_resource_ids'] and overlap==t['resource_steps_during_signal'] and sum(hist[-1].values())==t['resource_steps']
 assert times=={tuple(q):j for q,j in t['signal_event_times']};assert len(t['trace'])-finish==t['post_finish_steps']
 for i,s in enumerate(stages):assert s['normalization']['empty'] and hist[i]==s['normalization']['hist'];normal_replay(s['projection'],s['normalization'])
 return dict(kind=row['kind'],stages=len(stages),branches=row['branches'],native_steps=len(t['trace']),signal_completion=completed,first_tap=first_tap,extinction=extinct,finish=finish,peak=peak,bound=row['bound'],resource_recurrent_ceiling=row['resource_recurrent_ceiling'],remaining_retiring_agents=sum(len(g) for g in groups[:-1]),resource_steps=sum(hist[-1].values()),native_completion_checks=checks)

def main():
 rows=load('g152_cascade.json')['rows'];d=[r for r in rows if r['kind']=='matched_copy' and len(r['stages'])==6];r=next(r for r in rows if r['kind']=='recurrent_template_chain' and len(r['stages'])==4 and r['stages'][0]['template']=='264')
 print(json.dumps(dict(six_stage_matched=[replay(z,z['trials'][1]) for z in d],four_stage_recurrent_templates=replay(r,r['trials'][1])),indent=2))
if __name__=='__main__':main()
