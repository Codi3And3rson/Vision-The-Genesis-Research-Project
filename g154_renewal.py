"""Renewable binary constructor and productive-fission audit.
The first family is recurrent but has an explicit unbounded-growth schedule.
The second is a bounded search, not an impossibility theorem for all nets.
"""
import json,collections
from pathlib import Path
from g154_fold import lift
from g143_guard import clone,components
from g064_recurrence import canon
from g150_pump import unfold
from g135_identity import State
from g151_turnover import sub

def renewal():
    rows=[]
    for r in json.loads(Path('g153_recycle.json').read_text())['rows']:
        a=lift(r['root'],r['trace']);u=clone(a['root']);v=clone(a['final']);assert canon(u)==canon(v) and len(u.agents)==4 and not set(u.agents)&set(v.agents)
        assert a['native_steps']==4*r['cycles'] and a['peak']==4+4*max(b['batch'] for b in r['batches'])
        a.update(orientation=r['orientation'],cycles=r['cycles'],max_batch=max(b['batch'] for b in r['batches']));rows.append(a)
    return rows

def pumps():
    rows=[]
    for r in json.loads(Path('g150_compartment.json').read_text())['rows']:
        if not r['gain']:continue
        w=r['witness'];s=State(w['initial']);ev=unfold(w,12);ideal=set(r['ideal']);trace=[];nc=0;split=0
        for e,p in ev.items():
            if e[1] not in ideal:continue
            q=s.active()[p];s.step(q,e);trace.append(q);cs=components(s.u);nc=max(nc,len(cs));split+=len(cs)>1
        assert len(s.u.agents)==len(w['initial']['agents'])+12*r['gain']
        rows.append(dict(group=r['group'],id=r['id'],root=w['initial'],trace=trace,final=s.u.state(),gain=r['gain'],periods=12,max_components=nc,split_frontiers=split))
    return rows
if __name__=='__main__':
    r=renewal();p=pumps();Path('g154_renewal.json').write_text(json.dumps(dict(renewal=r,pumps=p),indent=2)+'\n');print('renewal',len(r),sum(a['cycles'] for a in r),sum(a['native_steps'] for a in r),[a['peak'] for a in r]);print('pumps',len(p),sum(len(x['trace']) for x in p),sum(x['split_frontiers'] for x in p),max(x['max_components'] for x in p))
