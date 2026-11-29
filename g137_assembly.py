"""Native three-event constructors and token-resolved delayed assembly replay."""
import json,itertools,random
from collections import Counter
from g137_inverse import *

def complete(row,order=(0,1)):
    u=clone(row['initial']);p=tuple(row['mixed']);assert p in u.active_pairs();n=u.next_id;u.rewrite(*p)
    gs=[tuple(q) for q in row['gates']];assert all(q in u.active_pairs() for q in gs)
    for i in order:u.rewrite(*gs[i])
    return u

def stress(row,upper,rng,delay=64,steps=128):
    """All nonconstructor interactions are replayed in the final product independently.
    Use exact target-agent labels, not chronological native IDs, for comparisons.
    """
    u=clone(row['initial']);v=clone(row['target']);mapping={int(a):int(b) for a,b in row['mapping'].items()};live={b:a for a,b in mapping.items() if b in u.agents};group={a:i for i,grp in enumerate(row['groups']) for a in grp};p=tuple(row['mixed']);gs=[tuple(q) for q in row['gates']];done=set();seq=[];peak=len(u.agents);counts=Counter();n0=u.next_id
    for t in range(delay+3):
        opts=u.active_pairs();assert opts
        cs=[q for q in opts if q==p or q in gs];other=[q for q in opts if q not in cs];q=rng.choice(opts if t<delay else cs)
        if q==p:
            assert not done;assert u.next_id>=n0;n=u.next_id;assert u.rewrite(*q)=='gamma-delta';done.add('M');seq.append('M')
            # update predictions for newborn IDs because unrelated rewrites may advance next_id
            oldgs=gs;gs=[tuple(sorted(n+(a-n0) if a>=n0 else a for a in q0)) for q0 in gs]
            for a,b in mapping.items():
                if b>=n0:live[n+b-n0]=a
        elif q in gs:
            k=gs.index(q);assert 'M' in done and k not in done;u.rewrite(*q);done.add(k);seq.append(k)
        else:
            assert all(a in live for a in q);r=tuple(sorted(live[a] for a in q));assert r in v.active_pairs();k=group[r[0]];assert group[r[1]]==k;n=u.next_id;m=v.next_id;rule=u.rewrite(*q);assert v.rewrite(*r)==rule
            for a in q:del live[a]
            for a in r:del group[a]
            assert u.next_id-n==v.next_id-m
            for a,b in zip(range(n,u.next_id),range(m,v.next_id)):live[a]=b;group[b]=k
            counts['before']+=1
        peak=max(peak,len(u.agents));assert peak<=upper+4
        if len(done)==3:break
    assert len(done)==3
    def eq():
        assert set(live)==set(u.agents) and set(live.values())==set(v.agents)
        assert {live[a]:s for a,s in u.agents.items()}==v.agents
        assert {(live[a],i):(live[b],j) for (a,i),(b,j) in u.wires.items()}==v.wires
        assert all(group[a]==group[b] for (a,i),(b,j) in v.wires.items())
    eq();counts['matches']+=1;counts['groups']=len(set(group.values()));assert counts['groups']==2
    for _ in range(steps):
        q=rng.choice(u.active_pairs());r=tuple(sorted(live[a] for a in q));assert r in v.active_pairs();k=group[r[0]];assert group[r[1]]==k;n=u.next_id;m=v.next_id;assert u.rewrite(*q)==v.rewrite(*r)
        for a in q:del live[a]
        for a in r:del group[a]
        for a,b in zip(range(n,u.next_id),range(m,v.next_id)):live[a]=b;group[b]=k
        eq();counts['matches']+=1;counts['after']+=1;peak=max(peak,len(u.agents));assert len(u.agents)<=upper
    return dict(counts,peak=peak,assembly_order=seq)

def run():
    cs=json.load(open('g136_cores.json'))['rows'];rng=random.Random(137001);summary=[];witnesses=[];totals=Counter()
    for i,j in itertools.combinations_with_replacement(range(len(cs)),2):
        a,b=cs[i],cs[j];stats,rows=candidates(clone(a['min_state']),clone(b['min_state']));upper=a['maximum']+b['maximum'];assert rows
        # Every candidate already independently replayed both gate orders. Stress four selected examples per pair.
        sample=rng.sample(rows,min(4,len(rows)));local=Counter()
        for r in sample:
            r['core_ids']=[a['id'],b['id']];r['product_maximum']=upper;r['root_upper_bound']=upper+4;r['trials']=[stress(r,upper,rng,d) for d in (0,8,16,32,64,128,256,512)]
            for t in r['trials']:local.update({k:t[k] for k in ('before','after','matches') if k in t})
            witnesses.append(r)
        totals.update(stats);totals.update(local);summary.append(dict(core_ids=[a['id'],b['id']],**stats,**local,root_population=len(rows[0]['initial']['agents']),product_maximum=upper,root_upper_bound=upper+4));print(a['id'],b['id'],stats,dict(local),flush=True)
    return dict(totals=dict(totals),pairs=summary,witnesses=witnesses)
if __name__=='__main__':json.dump(run(),open('g137_assembly.json','w'),indent=2)
