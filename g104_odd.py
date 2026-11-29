"""Five-agent synthesis from exact four-agent cycles. No runtime edits."""
from g104_defects import *
from g064_recurrence import mapping,verify_mapping
from g102_screen import screen,replay_cert
import glob

def cycle_sources():
    out={}
    for f in sorted(glob.glob('g103_carried_*.json')):
        for r in read(f):
            u=fresh(r['initial']);i,j=r['repeat']
            for p in r['pairs'][:i]:u.rewrite(*p)
            if len(u.agents)!=4:continue
            k=canon(u);ps=r['pairs'][i:j];v=fork(u)
            for p in ps:v.rewrite(*p)
            assert canon(v)==k and mapping(u,v)
            out.setdefault(k,(u.state(),ps,r['group'],r['index']))
    return list(out.values())

def insert(u,e,kind,i,j):
    v=fork(u);p,q=e;del v.wires[p];del v.wires[q];a=v.new_agent(kind);v.connect(p,(a,i));v.connect(q,(a,j));v.validate();return v,a

def run():
    seen=set();rows=[];c=Counter();wins=[]
    for s,ps,group,index in cycle_sources():
        u=fresh(s)
        for e in edges(u):
            for k in ('gamma','delta'):
                for i,j in product(range(3),repeat=2):
                    if i==j:continue
                    v,a=insert(u,e,k,i,j);key=(canon(v),rooted(v,a)[0]);c['generated']+=1
                    if key in seen:c['duplicate']+=1;continue
                    seen.add(key);init=v.state();root=rooted(v,a)[0];base=fork(u);path=[];outcome='no_return';peak=len(v.agents)
                    # Start fresh and use independent template per period, exact label mapping.
                    v=fresh(init);base=fork(u);path=[];peak=len(v.agents);outcome='no_return';nperiod=0
                    # map live base IDs to live inserted IDs; initially identity
                    bridge={x:x for x in base.agents}
                    for period in range(1,5):
                        templ=fork(u);m=mapping(templ,base);assert m
                        for pair in ps:
                            p=tuple(sorted(m[x] for x in pair));q=tuple(sorted(bridge[x] for x in p))
                            if q not in v.active_pairs():outcome='interrupted';break
                            nt,nb,nv=templ.next_id,base.next_id,v.next_id
                            r0=templ.rewrite(*pair);r1=base.rewrite(*p);r2=v.rewrite(*q);assert r0==r1==r2
                            for t,b,z in zip(range(nt,templ.next_id),range(nb,base.next_id),range(nv,v.next_id)):
                                m[t]=b;bridge[b]=z
                            path.append(q);peak=max(peak,len(v.agents))
                        if outcome=='interrupted':break
                        nperiod=period
                        if a in v.agents and len(rooted(v,a)[1])==len(v.agents) and rooted(v,a)[0]==root:
                            outcome='return';assert canon(v)==canon(fresh(init));break
                    c[outcome]+=1
                    if outcome=='return':
                        assert len(v.agents)==5 and a in v.agents
                        wins.append(dict(group=group,index=index,initial=init,anchor=a,pairs=path,periods=nperiod,peak=peak,terminal=v.state(),screen=screen(fresh(init))))
    return dict(counts=dict(c),sources=len(cycle_sources()),witnesses=wins,distinct_return_topologies=len({canon(fresh(r['initial'])) for r in wins}))

if __name__=='__main__':
    r=run();write('g104_odd.json',r);print(r['sources'],r['counts'],r['distinct_return_topologies'],Counter(w['periods'] for w in r['witnesses']),Counter(w['screen']['type'] if w['screen'] else None for w in r['witnesses']))
