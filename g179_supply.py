"""Exact local motif supply and restricted reverse plans."""
from g178_motifs import *
from g165_research import filtered
from g164_search import stitch

def supply(u,left,K):
    for i,k,e,f in motif_descriptions(u,left,K):
        v,p=inverse_ann(u,('gamma','delta')[i-1],e,f)
        assert any(set(p)&set(b) for b in blocks(v));yield i,k,v,p,4
    for i,sp in enumerate(('gamma','delta'),1):
        if not left[i]:continue
        c=int(sp=='delta')
        for e in wires(u):
            k=1 if all(cls(u,p)==1-c for p in e) else 2
            if k>K:continue
            for v,p in inverse_ann_small(u,sp,e):
                if any(set(p)&set(b) for b in blocks(v)):yield i,k,v,p,2

def validate_inverse(u,i,k,v,p):
    w=clone(v);assert w.rewrite(*p)==RULES[i] and defect(v,w)==k
    if i:assert w.agents==u.agents and w.wires==u.wires
    else:assert canon(w)==canon(u)

def key(i,k,v,p):return i,k,tuple(sorted(v.wires.items())),tuple(p)

def local_audit():
    rng=random.Random(179013);tot=collections.Counter();rows=[]
    for n in (2,4,6,8):
        for j in range(3):
            u=random_root(rng,n);stat=collections.Counter();expected=collections.Counter()
            for i,k,v,p in filtered(u,(0,1,1),2,stat):
                validate_inverse(u,i,k,v,p);ext=sum(v.wires[a,t][0] not in p for a in p for t in (1,2));tot['native_descriptions']+=1;tot['exterior_'+str(ext)]+=1
                if any(set(p)&set(b) for b in blocks(v)):expected[key(i,k,v,p)]+=1;tot['supply_'+str(ext)]+=1
            observed=collections.Counter(key(i,k,v,p) for i,k,v,p,_ in supply(u,(0,1,1),2));assert expected==observed
            rows.append(dict(n=n,seed_index=j,positive=sum(expected.values()),descriptions=stat['descriptions_admitted']))
    return dict(stats=dict(tot),rows=rows)

def plans(u,left,K,max_mixed=2):
    counts=collections.Counter();seen=set();maxrun=0;best=None
    for i,k,v,p,ext in supply(u,left,K):
        validate_inverse(u,i,k,v,p);counts['ann_supply_descriptions']+=1;counts['ext_'+str(ext)]+=1
        new=[b for b in sorted(blocks(v)) if set(p)&set(b)];counts['new_motif_incidences']+=len(new);counts['double_supply_descriptions']+=len(new)==2
        log=[(v.state(),p,u.state())]
        def descend(w,history,n,first=None):
            nonlocal maxrun,best
            for b in (first if first is not None else sorted(blocks(w))):
                x,pair=inverse_mixed(w,b);validate_inverse(w,0,0,x,pair);counts['mixed_inverse_checks']+=1;ll=history+[(x.state(),pair,w.state())];seen.add((n+1,i,k,canon(x)))
                if n+1>maxrun:
                    maxrun=n+1;end,tr=stitch(x,ll);assert canon(end)==canon(u);best=dict(predecessor=x.state(),trace=tr,final=end.state(),k=k,species=RULES[i],mixed=maxrun)
                if n+1<min(max_mixed,left[0]):descend(x,ll,n+1)
        if left[0]:descend(v,log,0,new)
    counts['unique_plan_endpoints']=len(seen)
    return dict(stats=dict(counts),max_mixed_run=maxrun,witness=best)

def two_ann_control():
    u=Universe(capacity=10000,fuel=1000000);a=u.new_agent('gamma');b=u.new_agent('delta')
    for i in range(3):u.connect((a,i),(b,i))
    assert not blocks(u);stats=collections.Counter();seen=set();ends=set();hist=collections.Counter();witness={}
    assert not list(supply(u,(1,1,1),4))
    for i,k,v,p in filtered(u,(0,1,1),2,collections.Counter()):
        validate_inverse(u,i,k,v,p);stats['first_descriptions']+=1;assert not blocks(v);code=(i,k,canon(v))
        if code in seen:continue
        seen.add(code);stats['first_unique']+=1;left=(1,int(i!=1),int(i!=2))
        for j,h,w,pair,ext in supply(v,left,2):
            validate_inverse(v,j,h,w,pair);stats['second_supply_descriptions']+=1
            for block in sorted(blocks(w)):
                x,r=inverse_mixed(w,block);validate_inverse(w,0,0,x,r);stats['mixed_checks']+=1
                endkey=(k+h,canon(x))
                if endkey in ends:continue
                ends.add(endkey);hist[k+h]+=1
                if str(k+h) not in witness:
                    end,tr=stitch(x,[(v.state(),p,u.state()),(w.state(),pair,v.state()),(x.state(),r,w.state())]);assert canon(end)==canon(u)
                    witness[str(k+h)]=dict(predecessor=x.state(),trace=tr,final=end.state())
    assert ends
    return dict(root=u.state(),stats=dict(stats),distinct_by_defect=dict(hist),witnesses=witness)

def run():
    a=local_audit();print('audit',a['stats'],flush=True);c=two_ann_control();print('control',c['stats'],c['distinct_by_defect'],flush=True)
    rows=[];tot=collections.Counter()
    for r in load('g178_results.json')['rows']:
        u=clone(r['target']);z=plans(u,tuple(r['q']),r['K'],2);rows.append(dict(label=r['label'],initial_motifs=len(blocks(u)),K=r['K'],**z));tot.update(z['stats']);print(r['label'],z['max_mixed_run'],z['stats'],flush=True)
    return dict(audit=a,control=c,rows=rows,totals=dict(tot))
if __name__=='__main__':
    z=run();open('g179_supply.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
