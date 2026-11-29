"""G105: erase postponement, exact binary projection and population envelope.
No kernel changes. All executions below are native Universe.rewrite calls.
The projection is an analytical construction, not a native reduction.
"""
from genesis_kernel import Universe, ARITY
from g064_recurrence import canon, rooted, matchings, verify_mapping
from g102_transport import iso
from g103_polarity import sign
from itertools import product
from collections import Counter
import json, random, glob
from pathlib import Path

BINARY={'gamma','delta'}
def read(p):return json.loads(Path(p).read_text())
def write(p,r):Path(p).write_text(json.dumps(r,separators=(',',':'))+'\n')
def clone(u,capacity=8192):
    v=Universe.from_state(u.state() if isinstance(u,Universe) else u);v.capacity=capacity;v.fuel=1000000;return v

def project(u):
    v=Universe(capacity=u.capacity,fuel=u.fuel,agents={a:k for a,k in u.agents.items() if k in BINARY},next_id=u.next_id,tick=u.tick)
    for p,q in u.wires.items():
        if p<q and p[0] in v.agents and q[0] in v.agents:v.connect(p,q)
    v.validate();return v

def binary_pairs(u):return [p for p in u.active_pairs() if all(u.agents[a] in BINARY for a in p)]
def mixed_pairs(u):return [p for p in binary_pairs(u) if u.agents[p[0]]!=u.agents[p[1]]]
def bipolar(u):return all(sign(u.agents[p[0]],p[1])!=sign(u.agents[q[0]],q[1]) for p,q in u.wires.items() if p[0] in u.agents and q[0] in u.agents and u.agents[p[0]] in BINARY and u.agents[q[0]] in BINARY)

def induced_check(a,b,m):
    live={x for x,k in a.agents.items() if k in BINARY};assert set(m)==live
    assert len(set(m.values()))==len(m) and all(a.agents[x]==b.agents[y] for x,y in m.items())
    expected={((m[x],i),(m[y],j)) for (x,i),(y,j) in a.wires.items() if x in live and y in live}
    vals=set(m.values());actual={(p,q) for p,q in b.wires.items() if p[0] in vals and q[0] in vals}
    assert expected==actual

def defer(initial,pairs,retain=False):
    """Replay every binary step, deferring every epsilon step.
    m tracks only live binary agents of the original trace. Erased original
    binaries remain in the replay but leave m. No replay ghost is selected.
    This realizes a binary-first prefix without editing either graph.
    """
    a=clone(initial);b=clone(initial);m={x:x for x,k in a.agents.items() if k in BINARY};c=Counter();trace=[];peak=len(b.agents);ap=peak;bpairs=[];e0=sum(k=='epsilon' for k in b.agents.values());induced_check(a,b,m)
    for pp in pairs:
        p=tuple(pp);assert p in a.active_pairs();kinds=[a.agents[x] for x in p];n=a.next_id
        if all(k in BINARY for k in kinds):
            q=tuple(sorted(m[x] for x in p));assert q in b.active_pairs();nb=b.next_id
            rb=b.rewrite(*q);ra=a.rewrite(*p);assert rb==ra;bpairs.append(q)
            for x in p:m.pop(x)
            for x,y in zip(range(n,a.next_id),range(nb,b.next_id)):m[x]=y
        else:
            for x in p:m.pop(x,None)
            ra=a.rewrite(*p)
        c[ra]+=1;induced_check(a,b,m)
        R=c['gamma-epsilon']+c['delta-epsilon'];A=c['epsilon-epsilon']
        assert len(b.agents)-len(a.agents)==2*A
        assert len(project(b).agents)-len(project(a).agents)==R
        assert sum(k=='epsilon' for k in b.agents.values())==e0
        peak=max(peak,len(b.agents));ap=max(ap,len(a.agents))
        if retain:trace.append([len(a.agents),len(b.agents),len(project(a).agents),len(project(b).agents)])
    # Replay the identical binary-only prefix on the epsilon-free projection.
    v=project(clone(initial));w=clone(initial)
    for p in bpairs:
        assert p in binary_pairs(w) and p in v.active_pairs()
        assert w.rewrite(*p)==v.rewrite(*p);assert v.agents==project(w).agents and v.wires==project(w).wires
    assert w.state()==b.state()
    return dict(counts=dict(c),original_peak=ap,deferred_peak=peak,original_end=len(a.agents),deferred_end=len(b.agents),binary_end=len(v.agents),original_binary_end=len(project(a).agents),binary_pairs=bpairs,terminal=a.state(),deferred_terminal=b.state(),projection_terminal=v.state(),trace=trace)

def cycle_trace(s,ps,rounds):
    t=clone(s);v=clone(s);root=canon(t);seq=[]
    for _ in range(rounds):
        m=iso(t,v);base=clone(t)
        for p in ps:
            q=tuple(sorted(m[x] for x in p));n=base.next_id;nv=v.next_id
            assert base.rewrite(*p)==v.rewrite(*q)
            m.update(zip(range(n,base.next_id),range(nv,v.next_id)));seq.append(q)
        assert canon(v)==root
    return seq

def inherited(rounds=8):
    rows=[]
    for f in sorted(glob.glob('g103_carried_*.json')):
        for r in read(f):
            u=clone(r['initial']);i,j=r['repeat']
            for p in r['pairs'][:i]:u.rewrite(*p)
            ps=r['pairs'][i:j];v=clone(u);hist=Counter(v.rewrite(*p) for p in ps);assert canon(v)==canon(u)
            if not hist['gamma-epsilon']+hist['delta-epsilon']:continue
            seq=cycle_trace(u.state(),ps,rounds);a=defer(u.state(),seq)
            assert a['original_end']==len(u.agents) and a['deferred_end']==len(u.agents)+2*rounds*hist['epsilon-epsilon']
            assert a['binary_end']==len(project(u).agents)+rounds*(hist['gamma-epsilon']+hist['delta-epsilon'])
            rows.append(dict(group=r['group'],index=r['index'],initial=u.state(),period=ps,rounds=rounds,period_rules=dict(hist),bipolar=bipolar(u),pairs=seq,**a))
    return rows

def four_cycles(rounds=128):
    rows=[]
    for r in read('g104_epsilon_polar.json')['bipolar_cycles']:
        u=clone(r['initial']);assert bipolar(u);ps=[x['pair'] for x in r['trace']];seq=cycle_trace(u.state(),ps,rounds);a=defer(u.state(),seq,True)
        assert a['original_peak']==6 and a['original_end']==4 and a['deferred_end']==4+2*rounds and a['binary_end']==2+2*rounds
        assert len(a['binary_pairs'])==rounds and set(a['counts'])=={'gamma-delta','gamma-epsilon','delta-epsilon','epsilon-epsilon'}
        rows.append(dict(group=r['group'],index=r['index'],initial=u.state(),period=ps,rounds=rounds,pairs=seq,**a))
    return rows

if __name__=='__main__':
    import sys
    if sys.argv[1]=='inherited':
        r=inherited();write('g105_inherited.json',r);print('records',len(r),'bipolar',sum(x['bipolar'] for x in r),'native',sum(len(x['pairs']) for x in r),'deferred',sum(len(x['binary_pairs']) for x in r),flush=True)
    else:
        r=four_cycles();write('g105_four.json',r);print([(x['index'],x['original_end'],x['deferred_end'],x['binary_end']) for x in r],flush=True)
