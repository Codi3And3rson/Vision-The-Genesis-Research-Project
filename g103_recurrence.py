"""Constructive bounded-path transport across conversion edges.
A finite conversion does not imply each schedule is bounded.
"""
from g103_equivalence import *
from g101_inverse import path_between
from g102_transport import transport
from pathlib import Path

def read(f):return json.load(open(f))
def keys_for(s,ps):
    u=fresh(s);keys=[];peak=len(u.agents)
    for p in ps:
        u.rewrite(*p);keys.append(canon(u));peak=max(peak,len(u.agents))
    return u,keys,peak

def source_cycles():
    cycles={};groups={}
    def add(g,i,s,ps):
        t,keys,peak=keys_for(s,ps);k=canon(fresh(s));assert keys and keys[-1]==k,(g,i)
        groups[(g,i)]=(s,keys,peak)
        cycles.setdefault(k,(s,keys,peak))
    for i,r in enumerate(read('g094_general.json')['cycle_entries']):add('inherited',i,r['entry'],r['pairs'])
    for i,r in enumerate(read('g094_register.json')['witnesses']):add('scaffold',i,r['initial'],r['pairs'])
    for i,r in enumerate([r for n in (4,6,8) for r in read(f'g095_search_{n}.json')['witnesses']]):add('new',i,r['entry'],r['pairs'])
    out={}
    for i,r in enumerate(read('g095_cycle_growth.json')):
        s,keys,peak=groups[(r['group'],r['index'])];assert canon(fresh(s))==canon(fresh(r['initial']))
        out[('G095',i)]=(r['initial'],keys,peak,[])
    for i,r in enumerate(read('g097_recurrence_results.json')['rows']):
        add('G097',i,r['entry'],r['period']);s,keys,peak=groups[('G097',i)];out[('G097',i)]=(s,keys,peak,[])
    m={r['index']:r for f in sorted(Path('.').glob('g101_mutations_*_*.json')) for r in read(f)}
    for i,r in enumerate(read('g101_long.json')):
        z=m[r['index']]['search'];a=next(x for x in z['returns'] if x['length']==16)
        add('G101',i,z['initial'],a['pairs']);s,keys,peak=groups[('G101',i)];assert canon(fresh(s))==canon(fresh(r['terminal']));out[('G101',i)]=(r['terminal'],keys,peak,[])
    for i,r in enumerate(read('g102_hidden.json')['rows']):
        s,keys,peak=cycles[canon(fresh(r['initial']))]
        # Source IDs may differ, but canonical path is valid.
        u=fresh(r['initial']);w=fork(u);rule=w.rewrite(*r['pair']);assert canon(w)==canon(fresh(r['target']))
        out[('G102_hidden',i)]=(r['initial'],keys,peak,[dict(direction='forward',pair=r['pair'],rule=rule,state=r['target'])])
    return out

def move_keys(s,keys,path):
    u=fresh(s);stats=Counter()
    for e in path:
        v=fresh(e['state'])
        if e['direction']=='forward':
            end,ps,_,_=path_between(u,keys);r=transport(u.state(),e['pair'],ps)
            # Alternative sequence begins with the conversion edge. Subsequent
            # native IDs are those generated from the actual source.
            w=fork(u);w.rewrite(*e['pair']);assert canon(w)==canon(v)
            end,keys,peak=keys_for(w.state(),r['alternative_prefix'][1:]);stats.update(r['counts']);stats['forward_edges']+=1
        else:
            w=fork(v);w.rewrite(*e['pair']);assert canon(w)==canon(u)
            keys=[canon(u)]+keys;stats['reverse_edges']+=1
        u=v
    return u,keys,dict(stats)

def carry(r,cycle,rounds=4):
    s,keys,peak,lead=cycle;path=lead+r['path'];u,keys,c=move_keys(s,keys*rounds,path)
    assert canon(u)==canon(fresh(r['core']));end,ps,_,newpeak=path_between(u,keys)
    seen={canon(u):0};v=fork(u);repeat=None
    for i,p in enumerate(ps,1):
        v.rewrite(*p);k=canon(v)
        if k in seen and repeat is None:repeat=(seen[k],i)
        seen[k]=i
    assert len(ps)>=len(cycle[1])*rounds-len(path)
    assert newpeak<=max(peak+2*len(path),len(u.agents))
    return dict(group=r['group'],index=r['index'],initial=u.state(),source_period=len(cycle[1]),source_peak=peak,rounds=rounds,converted_steps=len(path),pairs=ps,peak=newpeak,repeat=repeat,counts=c)

if __name__=='__main__':
    import sys
    lo,hi=map(int,sys.argv[1:]);cycles=source_cycles();print('cycles verified',len(cycles),flush=True)
    rs=read('g103_cores_0_50.json')+read('g103_cores_50_end.json');rows=[]
    for r in rs[lo:hi]:
        a=carry(r,cycles[(r['group'],r['index'])]);rows.append(a)
    json.dump(rows,open(f'g103_carried_{lo}_{hi}.json','w'),separators=(',',':'));print('rows',len(rows),'recurrence',sum(a['repeat'] is not None for a in rows),'steps',sum(len(a['pairs']) for a in rows),flush=True)
