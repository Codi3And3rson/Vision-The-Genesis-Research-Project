"""Two complete inverse layers on short small-net controls."""
from g165_research import *
def run():
    rng=random.Random(165006);rows=[];classes=set()
    for j in range(100):
        P=random_root(rng,2);u=clone(P);trace=[]
        for _ in range(3):
            if not u.active_pairs():break
            p=rng.choice(u.active_pairs());u.rewrite(*p);trace.append(p)
        if len(trace)!=3:continue
        T,q,K=ledger_trace(P,trace)
        if (q,K) in classes:continue
        # At most one annihilation, to keep both inverse layers tractable.
        if q[1]+q[2]>1:continue
        r=meet(P,T,q,K,1,bcap=10000);assert r['matches'] or not r['complete'];r.update(root=P.state(),target=T.state(),seed_index=j);rows.append(r);classes.add((q,K));print(j,q,K,r['complete'],r['backward_layers'],r['matches'],flush=True)
        if len(rows)>=3:break
    return rows
if __name__=='__main__':save('g165_deep.json',dict(rows=run()))
