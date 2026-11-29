"""Independent standard-library native replay of G151 retirement and survival."""
import json,collections
from pathlib import Path
from g143_guard import clone,same,wires
from g151_turnover import sub,load
from g144_conditional import native_completion

def normal_replay(state,record):
 u=clone(state);hist=collections.Counter();peak=len(u.agents)
 for q in record['trace']:
  assert tuple(q) in u.active_pairs();hist[u.rewrite(*q)]+=1;peak=max(peak,len(u.agents))
 assert not u.active_pairs() and same(u,clone(record['terminal'])) and peak==record['peak'] and hist==record['hist']
 assert (not u.agents)==record['empty'];return len(record['trace'])

def replay(row,t,interval=16):
 u=clone(row['root']);v=clone(row['projection']);pending=set(map(tuple,row['taps']+row['relay_pairs']));ids=set(row['resource_ids']);pids=set(v.agents)-ids;hist=collections.Counter();checks=0;peak=len(u.agents);extinct=None;complete=None;first=None
 assert same(native_completion(u,pending,None),v)
 for j,q in enumerate(t['trace'],1):
  q=tuple(q);n=u.next_id;assert q in u.active_pairs();rule=u.rewrite(*q)
  if q in pending:
   assert rule=='delta-delta';pending.remove(q)
   if not pending:complete=j
  else:
   v.next_id=n;assert q in v.active_pairs();assert v.rewrite(*q)==rule
   group=pids if q[0] in pids else ids;assert set(q)<=group;group.difference_update(q);group.update(range(n,u.next_id))
   if group is pids:
    hist[rule]+=1
    if first is None and 'epsilon' in rule and rule!='epsilon-epsilon':first=j
    if not pids and extinct is None:extinct=j
  peak=max(peak,len(u.agents));assert peak<=t['bound']
  if j%interval==0 or j==complete or j==extinct or j==len(t['trace']):
   assert same(native_completion(u,pending,None),v);checks+=1
 assert not pending and same(u,v) and same(u,clone(t['output'])) and peak==t['peak'] and hist==t['parent_hist'] and extinct==t['extinct'] and first==t['first_erase'] and complete==t['complete']
 assert sorted(ids)==t['final_resource_ids'] and sorted(pids)==t['final_parent_ids']
 if row['retirement']:
  assert not pids and hist==row['retirement']['hist'];normal_replay(row['parent_projection'],row['retirement'])
 else:assert pids and all(u.agents[a]!='epsilon' for a in pids)
 return dict(parent=row['parent'],branch=row['branch'],split=row['split'],native_steps=len(t['trace']),retirement_steps=sum(hist.values()) if row['retirement'] else None,signal_complete_at=complete,first_binary_erasure_at=first,parent_extinction_at=extinct,resource_steps=t['resource_steps'],resource_recurrent_ceiling=row['resource_recurrent_ceiling'],final_parent_agents=len(pids),observed_peak=peak,certified_root_bound=t['bound'],native_completion_checks=checks)

def main():
 rows=load('g151_turnover.json')['rows'];r=next(x for x in rows if x['parent']=='264' and x['branch']==0 and x['split']==1);c=next(x for x in rows if x['parent']=='264' and x['branch']==2 and x['split']==2);e=next(x for x in load('g151_erasure.json')['rows'] if x['parent']=='264')
 print(json.dumps(dict(retirement=replay(r,r['trials'][0]),survival_control=replay(c,c['trials'][0]),capped_wire_rewrites=normal_replay(e['capped'],e['reference'])),indent=2))
if __name__=='__main__':main()
