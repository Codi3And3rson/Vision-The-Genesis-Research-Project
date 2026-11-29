"""Backward construction search; all prepared roots independently replayed natively."""
import json,itertools,random
from g137_inverse import *
from g138_signals import delayed

def replay(initial,seq):
    u=clone(initial);start=set(u.agents);born={};pops=[len(start)];cs=[len(components(u))];rules=[]
    for k,p in enumerate(seq):
        assert tuple(p) in u.active_pairs();n=u.next_id;rules.append(u.rewrite(*p));born.update({i:k for i in range(n,u.next_id)});pops.append(len(u.agents));cs.append(len(components(u)))
    groups=components(u);surv=[sorted(g-start) for g in groups];assert len(groups)==2
    return u,dict(populations=pops,components=cs,rules=rules,surviving_newborns=surv,ancestry={i:born[i] for g in surv for i in g},total_newborns=len(born),surviving_count=sum(map(len,surv)))

def prepend(row,rng,budget=2500):
    u=clone(row['initial']);ws=wirelist(u);opts=list(itertools.product(itertools.combinations(ws,2),('gamma','delta'),(0,1),(0,1)));rng.shuffle(opts);seen=set();best=[];stats=dict(attempts=0,squares=0,valid=0);target=clone(row['output']);key=canon(target)
    for ((x,y),(c,d)),sp,i,j in opts[:budget]:
        stats['attempts']+=1
        if i:x,y=y,x
        if j:c,d=d,c
        v=clone(u);cut(v,x,y);cut(v,c,d);g=gate(v,(x,c,y,d) if sp=='delta' else (x,c,d,y),sp)
        for sq in squares(v):
            if len(set(sq)&set(g))!=1:continue
            stats['squares']+=1
            root,p,m=compress(v,sq);q=tuple(sorted(m[z] for z in g));t=clone(root);t.rewrite(*p);t.rewrite(*q)
            mp={i:m[i] for i in u.agents};assert t.agents=={mp[i]:s for i,s in u.agents.items()} and t.wires=={(mp[i],j):(mp[k],l) for (i,j),(k,l) in u.wires.items()}
            if len(components(root))!=1:continue
            k=canon(root)
            if k in seen:continue
            seen.add(k);seq=[p,q];orig=clone(row['initial'])
            for pp in row['sequence']:
                rr=tuple(sorted(mp[i] for i in pp));seq.append(rr);n=t.next_id;nn=orig.next_id;assert t.rewrite(*rr)==orig.rewrite(*pp);mp.update(zip(range(nn,orig.next_id),range(n,t.next_id)))
            assert t.agents=={mp[i]:s for i,s in target.agents.items()} and t.wires=={(mp[i],j):(mp[k],l) for (i,j),(k,l) in target.wires.items()}
            assert canon(t)==key
            t,ev=replay(root,seq);stats['valid']+=1
            r=dict(initial=root.state(),sequence=seq,output=t.state(),output_bound=row['output_bound'],root_upper_bound=row['root_upper_bound']+2,**ev)
            best.append(r)
    best.sort(key=lambda r:(r['surviving_count'],min(map(len,r['surviving_newborns']))),reverse=True)
    return stats,best

def run():
    rng=random.Random(138002);seed=json.load(open('g137_seed.json'));w=seed['witness'];initial=w['initial'];seq=seed['assembly']['sequence'];u,ev=replay(initial,seq);r=dict(initial=initial,sequence=seq,output=u.state(),output_bound=seed['product_maximum'],root_upper_bound=seed['root_upper_bound'],**ev);rows=[r];stats=[]
    for d in range(4):
        st,bs=prepend(r,rng,2500);stats.append(st);print(d,st,'best',bs[0]['surviving_count'] if bs else None,flush=True)
        if not bs:break
        r=bs[0];rows.append(r)
    for r in rows:r['trials']=[delayed(r,rng,d,256) for d in (0,16,64,256,512,1024)]
    return dict(rows=rows,search=stats)
if __name__=='__main__':json.dump(run(),open('g138_stages.json','w'),indent=2)
