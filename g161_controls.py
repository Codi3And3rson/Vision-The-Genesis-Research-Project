"""Positive ledger controls: exact structural budget and old daughter release,
but no assertion of returning constructor. All prescribed pairs initially active."""
from g161_search import *
from g143_guard import insert

def build(d,defect,seed):
    rng=random.Random(seed);m=12+2*defect;g=2+defect;a=4+defect
    # equal counts of A/B auxiliary ports; construct a connected random shell.
    while True:
        u=Universe(capacity=10000,fuel=1000000);mix=[];A=[];B=[]
        for _ in range(m):
            x=u.new_agent('gamma');y=u.new_agent('delta');u.connect((x,0),(y,0));mix.append((x,y));A.extend((x,i) for i in (1,2));B.extend((y,i) for i in (1,2))
        rng.shuffle(A);rng.shuffle(B);k=8+2*defect
        for P in (A,B):
            for x,y in zip(P[:2*k:2],P[1:2*k:2]):u.connect(x,y)
        for x,y in zip(A[2*k:],B[2*k:]):u.connect(x,y)
        if len(components(u))==1:break
    # product preserves IDs? record mapping explicitly
    v,(Q,O)=product(u,d);mp=dict(zip(sorted(u.agents),sorted(Q)));mix=[tuple(mp[x] for x in p) for p in mix];D=sub(v,O)
    ws=collections.defaultdict(list)
    for e in wires(v):
        if all(x in Q for x,i in e) and cls(v,e[0])==cls(v,e[1]):ws[cls(v,e[0])].append(e)
    for es in ws.values():rng.shuffle(es)
    e=rng.choice([e for e in wires(D) if cls(D,e[0])==cls(D,e[1])==0]);guard=[]
    def attach(w,e,k):
        z=insert(v,w,e,'direct_'+k);p=tuple(z['ids']);guard.append(p);return p
    release=attach(ws[0].pop(),e,'delta')
    for _ in range(a-1):attach(ws[0].pop(),ws[0].pop(),'delta')
    for _ in range(2):attach(ws[1].pop(),ws[1].pop(),'gamma')
    bad=None
    if defect:bad=attach(ws[1].pop(),ws[0].pop(),'gamma')
    assert len(components(v))==1 and set(mix+guard)<=set(v.active_pairs());assert len(mix+guard)==18+4*defect
    return v,D,release,bad,mix+guard

def run():
    d=clone(load('g136_cores.json')['rows'][2]['min_state']);rows=[]
    for defect in (0,1):
        for seed in range(12):
            u,D,release,bad,events=build(d,defect,161500+seed+100*defect);initial=u.state();base=phi(u);rng=random.Random(161700+seed);orders=[events.copy(),events[::-1]];z=events.copy();rng.shuffle(z);orders.append(z);ends=[];trials=[]
            for order in orders:
                v=clone(u);gains=[];peak=len(v.agents);sep=None
                for j,p in enumerate(order,1):
                    h=phi(v);v.rewrite(*p);gain=phi(v)-h;assert gain==(-3 if p==bad else 1);gains.append(gain);peak=max(peak,len(v.agents))
                    if p==release:assert set(D.agents) in components(v);sep=j
                assert phi(v)-base==18;assert sub(v,set(D.agents)).wires==D.wires
                remainder=sub(v,set(v.agents)-set(D.agents));assert len(remainder.agents)==len(u.agents);assert collections.Counter(remainder.agents.values())==collections.Counter(u.agents.values());assert len(components(remainder))==1
                restored=mapping(u,remainder);assert restored is None;ends.append(canon(v));trials.append(dict(trace=order,gains=gains,final=v.state(),peak=peak,separation_step=sep,returning=False))
            assert all(x==ends[0] for x in ends)
            # prove daughter still behaves as known core with actual random steps
            v=clone(D);v.capacity=10000;v.fuel=1000000;old=set(v.agents);tr=[]
            for _ in range(128):
                p=rng.choice(v.active_pairs());v.rewrite(*p);tr.append(p);assert 12<=len(v.agents)<=52
            assert not old&set(v.agents)
            rows.append(dict(defects=defect,root=initial,donor=D.state(),release=release,bad=bad,trials=trials,continuation=tr,continuation_final=v.state()))
    return dict(rows=rows,stats=dict(roots=len(rows),trials=sum(len(r['trials']) for r in rows),events=sum(len(t['trace']) for r in rows for t in r['trials']),continuation_steps=sum(len(r['continuation']) for r in rows)))
if __name__=='__main__':
    z=run();save('g161_controls.json',z);print(z['stats'])
