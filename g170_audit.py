"""Independent native replay audit and positive target controls."""
from g170_dynamic import *

def check(R,h,o,m):
    u,_,ids=h.replay(R,m);inv={a:b for b,a in ids.items()};a,w=o.topology(m)
    assert a=={inv[x]:s for x,s in u.agents.items()}
    assert w=={edge((inv[x],i),(inv[y],j)) for (x,i),(y,j) in wires(u)}
    assert o.potential(m)==phi(u)
    return o.defect(m)

def audit():
    rows=[];rng=random.Random(170001)
    for r in load('g169_audit.json')['rows']:
        R=clone(r['root']);q=tuple(r['q']);h,b=quota_wave(R,q);o=Paths(R,h);seen={0};todo=[0];edges=0
        while todo:
            m=todo.pop();k=check(R,h,o,m);used=h.counts(m)
            for i,e in enumerate(h.events):
                if m>>i&1 or used[e['rule']]==q[e['rule']] or e['closure']&~m!=1<<i:continue
                n=m|1<<i;assert 0<=o.defect(n)-k<=2;edges+=1
                if n not in seen:seen.add(n);todo.append(n)
        assert len(seen)==r['ideals'];rows.append(dict(label=r['label'],ideals=len(seen),edges=edges,terms=len(o.terms)))
    high=[]
    for r in load('g168_repair.json')['rows']:
        R=clone(r['remainder']);P=clone(r['root'])
        for K in (3,4):
            q=quota(R,P,K);h,b=quota_wave(R,q);o=Paths(R,h);seen={0};edges=0
            for j in range(24):
                m=0
                for _ in range(sum(q)):
                    c=h.counts(m);opts=[i for i,e in enumerate(h.events) if not m>>i&1 and c[e['rule']]<q[e['rule']] and e['closure']&~m==1<<i]
                    if not opts:break
                    n=m|1<<rng.choice(opts);assert 0<=o.defect(n)-o.defect(m)<=2;edges+=1;m=n;seen.add(m)
            for m in seen:check(R,h,o,m)
            high.append(dict(label=r['label'],K=K,ideals=len(seen),edges=edges,terms=len(o.terms)))
    pos=[];states,tr=phase_states()
    for i in (9,21,26,41,42):
        R=clone(states[i]);P,q,K=ledger_trace(R,tr[i:i+4]);z=dynamic(R,P,K,100000);assert z['witness'];v,c,k=ledger_trace(R,z['witness']['trace']);assert canon(v)==canon(P) and c==q and k==K;pos.append(dict(window=i,result=z))
    return dict(short=rows,high=high,positive=pos)
if __name__=='__main__':
    z=audit();save('g170_audit.json',z);print('short',sum(r['ideals'] for r in z['short']),'high',sum(r['ideals'] for r in z['high']),'positive',len(z['positive']))
