"""Fair exact connected recurrence excludes persistent independent emission.
Replay finite alternate prefixes and complete to an exact reference boundary.
"""
import json,random,collections
from pathlib import Path
from g143_guard import clone,components
from g135_identity import State
from g064_recurrence import mapping
from g150_pump import unfold
from g134_demo import mapped

def load(n):return json.loads(Path(n).read_text())
def run():
    rows=[];rng=random.Random(155020);pumps={(r['group'],r['id']):r for r in load('g154_renewal.json')['pumps']}
    for i,r in enumerate(load('g150_compartment.json')['rows']):
        w=r['witness'];root=clone(w['initial']);assert len(components(root))==1;T=len(w['trace']);L=max(16,r['max_birth_lag']+3);ev=unfold(w,L);lookup={p:e for e,p in ev.items()};assert len(lookup)==len(ev);birth_consumers={t:e for e,p in ev.items() for t in p};assert all(('initial',a) in birth_consumers for a in root.agents)
        # Every initial agent consumed within a finite number of reference periods.
        turnover=max(birth_consumers['initial',a][0]+1 for a in root.agents);trials=[];spec=[('random',32),('random',64)]
        if r['gain']:spec.append(('pump',len(pumps[r['group'],r['id']]['trace'])))
        for mode,steps in spec:
            s=State(root);trace=[];peak=len(s.u.agents);split=0;refchecks=0
            for j in range(steps):
                ps=s.u.active_pairs();assert ps;q=tuple(pumps[r['group'],r['id']]['trace'][j]) if mode=='pump' else rng.choice(ps);p=s.pair(q)
                if p not in lookup:
                    L=max(L*2,steps+1);ev=unfold(w,L);lookup={p:e for e,p in ev.items()};assert len(lookup)==len(ev)
                e=lookup[p];assert e not in s.done;s.step(q,e);trace.append(q);peak=max(peak,len(s.u.agents));split+=len(components(s.u))>1
            prefix=s.u.state();K=max(e[0] for e in s.done)+1;completion=[]
            for e,p in ev.items():
                if e[0]>=K:break
                if e in s.done:continue
                q=s.active()[p];s.step(q,e);completion.append(q);peak=max(peak,len(s.u.agents));split+=len(components(s.u))>1
            y=State(root)
            for e,p in ev.items():
                if e[0]>=K:break
                y.step(y.active()[p],e);refchecks+=1
            assert s.graph()==y.graph();m=mapping(root,s.u);assert m and mapped(root,s.u,m);assert len(s.done)==K*T
            trials.append(dict(mode=mode,prefix=trace,prefix_state=prefix,completion=completion,final=s.u.state(),mapping=m,periods=K,peak=peak,split_frontiers=split,reference_steps=refchecks))
        rows.append(dict(group=r['group'],id=r['id'],gain=r['gain'],witness=w,turnover_periods=turnover,trials=trials))
        if (i+1)%20==0:print(i+1,sum(len(x['trials']) for x in rows),flush=True)
    Path('g155_reconverge.json').write_text(json.dumps(dict(rows=rows),indent=2)+'\n');print('done',len(rows),sum(len(x['trials']) for x in rows),flush=True)
if __name__=='__main__':run()
