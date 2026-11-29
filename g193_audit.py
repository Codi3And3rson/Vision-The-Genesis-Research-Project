"""Independent forward inventory validation and native certificate audit."""
from g193_research import *
from itertools import product

def forward(a,depth):
    d={(a,False):0};q=deque(d)
    while q:
        x,f=q.popleft();n=d[(x,f)]
        if n==depth:continue
        for i,(v,r) in enumerate(zip(RULE_VECTORS,REQ)):
            if any(a<b for a,b in zip(x,r)):continue
            k=(add(x,v),f or i in SPLIT)
            if k not in d:d[k]=n+1;q.append(k)
    return d

def audit(z):
    stats=Counter();depth=5
    # Compare all pairs in a finite species lattice, plus all reachable endpoints.
    sources=[x for x in product(range(4),repeat=3) if sum(x)<=8]
    targets=sources
    for a in sources:
        f=forward(a,depth)
        for b in set(targets)|{x for x,_ in f}:
            for split in (False,True):
                want=f.get((b,True),INF) if split else min(f.get((b,True),INF),f.get((b,False),INF))
                got=bound(a,b,'inventory',depth,split);v=bound(a,b,'ledger',depth,split);pop=bound(a,b,'population',depth,split)
                assert got==want and v<=got and (v==INF or pop<=v),(a,b,split,got,want,v,pop)
                stats['forward_reverse_comparisons']+=1;stats['inventory_stronger']+=int(got>v);stats['ledger_stronger']+=int(v>pop)
    old=read('g192_evidence.json');ws=read('g064_results.json')['witnesses'];Ds=[ready(w['initial']) for w in ws]
    for rows,T in [(rs,Ds[i]) for i,rs in enumerate(old['daughter_repairs'])]+[(rs,ready(r['initial'])) for rs,r in zip(old['parent_repairs'],old['rows'])]:
        for r in rows:
            u=ready(r['initial']);n=len(r['trace']);target=species(T)
            for i,p in enumerate(r['trace']):
                rem=n-i;assert bound(species(u),target,'inventory',rem)<=rem
                u.rewrite(*p);stats['repair_steps']+=1
            assert canon(u)==canon(T);stats['repair_certificates']+=1
    for r in z['controls']:
        D=Ds[r['daughter']];goal=add(species(D),species(D));expected=tuple(sorted(canon(D)+canon(D)))
        for res in r['results']:
            assert res['status']=='hit';u=ready(r['initial']);t=res['hit']['trace']
            for i,p in enumerate(t):
                rem=len(t)-i;assert bound(species(u),goal,'inventory',rem,len(components(u))==1)<=rem
                u.rewrite(*p);stats['control_steps']+=1
            assert u.state()==res['hit']['final'] and canon(u)==expected;stats['control_certificates']+=1
    # Each actual positive search result must replay, including any experimental hit.
    for r in z['rows']:
        P=ready(r['initial'])
        for tier in r['tiers']:
            assert len({(x['depth'],x['cap'],x['branchcap']) for x in tier})==1
            for x in tier:
                assert x['states']<=x['cap'];stats['matched_searches']+=1
                if x['hit']:
                    u=ready(r['initial']);D=Ds[x['hit']['daughter']]
                    for p in x['hit']['trace']:u.rewrite(*p);stats['candidate_hit_steps']+=1
                    assert u.state()==x['hit']['final'] and canon(u)==tuple(sorted(canon(P)+canon(D)))
    examples=[]
    for a,b in [((2,2,0),(4,4,0)),((2,2,0),(6,2,0)),((4,0,0),(2,2,0)),((2,2,2),(2,2,4)),((0,0,2),(2,2,0))]:
        examples.append(dict(source=a,target=b,population=bound(a,b,'population',14),ledger=bound(a,b,'ledger',14),inventory=bound(a,b,'inventory',14),split_ledger=bound(a,b,'ledger',14,True),split_inventory=bound(a,b,'inventory',14,True)))
    return dict(stats=dict(stats),examples=examples)

if __name__=='__main__':
    z=audit(read('g193_evidence.json'));open('g193_audit.json','w').write(json.dumps(z,separators=(',',':'))+'\n');print(json.dumps(z,indent=2))
