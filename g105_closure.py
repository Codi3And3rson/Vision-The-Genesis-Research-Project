"""Exact finite all-order closure of G105 terminating bipolar nets.
Native replay of every saved classification, including growth witnesses.
"""
from g105_audit import *

def exact_terminal(row):
    u=clone(row['initial']);N=len(u.agents);C=len(row['pairs']);L=C+len(row['tail']);B=N+2*C;root=canon(u)
    q=deque([(u,0)]);seen={root:0};c=Counter();peak=N;terminal=set();lens=set()
    while q:
        v,d=q.popleft();c['states']+=1;peak=max(peak,len(v.agents));assert bipolar(v) and len(v.agents)<=B and d<=L
        ps=v.active_pairs()
        if not ps:terminal.add(canon(v));lens.add(d);continue
        assert d<L
        for p in ps:
            w=clone(v);r=w.rewrite(*p);assert r not in ('gamma-gamma','delta-delta');h=canon(w);c['transitions']+=1
            if h in seen:assert seen[h]==d+1
            else:seen[h]=d+1;q.append((w,d+1))
    assert len(terminal)==1 and lens=={L} and peak==B and terminal=={canon(clone(row['terminal']))}
    return dict(states=c['states'],transitions=c['transitions'],peak=peak,normalization_length=L,mixed_count=C,initial_population=N)

def verify_small():
    rs=read('g105_small.json')['rows'];re={canon(clone(x['initial'])):x for x in read('g105_small_refined.json')['rows']};stats=Counter();rows=[]
    for i,r in enumerate(rs):
        u=clone(r['initial']);assert bipolar(u);v=clone(u)
        for p in r['pairs']:assert v.rewrite(*p)=='gamma-delta'
        assert v.state()==r['boundary'];stats['prefix_steps']+=len(r['pairs'])
        if r['status']=='terminal':
            for p in r['tail']:assert v.rewrite(*p) in ('gamma-epsilon','delta-epsilon','epsilon-epsilon')
            assert not v.active_pairs() and v.state()==r['terminal'];a=exact_terminal(r);stats['terminating']+=1;stats['exact_states']+=a['states'];stats['exact_transitions']+=a['transitions'];stats['tail_steps']+=len(r['tail']);rows.append(dict(index=i,**a))
        elif r['status']=='cycle':
            c=r['cycle'];n=len(v.agents);k=len(c)
            for _ in range(4):c,_=round_step(v,c)
            assert len(v.agents)==n+8*k;stats['cycle']+=1;stats['cycle_rewrites']+=4*k
        else:
            a=re[canon(u)];assert a['prefix']==r['pairs'] and a['boundary']==r['boundary'];inc=replay_cert(v,a['witness'],4);assert inc>0;stats['catalogue']+=1
    return dict(stats=dict(stats),terminal_closures=rows)

if __name__=='__main__':
    r=verify_small();write('g105_closure.json',r);print(r['stats'])
