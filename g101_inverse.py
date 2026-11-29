"""Target-directed inverse native synthesis. Host only constructs search candidates;
all alleged edges and returned periods are checked by the unchanged native kernel.
Inverse commutation is exact; inverse annihilation uses independent splice slots
(two edges, one edge/one free port, two free ports, or unused slots). Internal
auxiliary bridges between the two slots are intentionally outside this grammar.
"""
from collections import Counter,deque
from itertools import combinations,product
import random,json
from genesis_kernel import Universe,ARITY
from g064_recurrence import canon,rooted,mapping,verify_mapping,native_step
from g095_cycle_growth import directed_cycle,round_step
from g082_inverse import inverse_comm

def fork(u):return Universe.from_state(u.state())
def edges(u):return sorted((a,b) for a,b in u.wires.items() if a<b)
def fresh(s):
    u=Universe.from_state(s);u.capacity=256;u.fuel=1000000;return u

def inverse_ann(u,focus=False):
    """Independent splice-slot grammar, including free and empty slots."""
    es=edges(u);fs=[(a,p) for a,k in sorted(u.agents.items()) for p in range(ARITY[k]+1) if (a,p) not in u.wires]
    slots=[(e,e) for e in es]+[(None,(p,None)) for p in fs]+[(None,(None,None))]
    for i,j in combinations(range(len(slots)),2):
        e1,f=slots[i];e2,g=slots[j]
        if focus and not any(e and e[0][1]==e[1][1]==0 for e in (e1,e2)):continue
        rest=[e for e in es if e not in (e1,e2)]
        for k in ('gamma','delta'):
            # Slots exchange and orientation; same-node symmetry dedup later.
            for sw,rev1,rev2 in product((0,1),repeat=3):
                h,l=(g,f) if sw else (f,g)
                if rev1:h=h[::-1]
                if rev2:l=l[::-1]
                a=u.next_id;b=a+1
                v=Universe(capacity=256,fuel=1000000,agents=dict(u.agents),next_id=b+1)
                v.agents[a]=v.agents[b]=k
                for x,y in rest:v.connect(x,y)
                v.connect((a,0),(b,0))
                for x,y in zip(h,((a,1),(b,2 if k=='gamma' else 1))):
                    if x is not None:v.connect(x,y)
                for x,y in zip(l,((a,2),(b,1 if k=='gamma' else 2))):
                    if x is not None:v.connect(x,y)
                yield v,(a,b)

def predecessor(u,rng,ann_limit=48,focus=False):
    """Keep all inverse comms and a deterministic reservoir of inverse annihilations.
    Every yielded predecessor gets an independent forward round-trip check."""
    key=canon(u);seen=set();choices=[];stats=Counter()
    for v,p in inverse_comm(u):
        v.capacity=256;v.fuel=1000000;k=canon(v)
        if k in seen:continue
        seen.add(k);w=fork(v);assert w.rewrite(*p)=='gamma-delta' and canon(w)==key
        stats['comm']+=1;choices.append((v,p,k))
    # Enumerate labelled options but sample before canonicalizing (cheap and explicit).
    pool=[];n=0
    for v,p in inverse_ann(u,focus):
        n+=1
        if len(pool)<ann_limit:pool.append((v,p))
        else:
            j=rng.randrange(n)
            if j<ann_limit:pool[j]=(v,p)
    stats['ann_labelled_generated']=n
    for v,p in pool:
        k=canon(v)
        if k in seen:continue
        seen.add(k);w=fork(v);rule=w.rewrite(*p);assert rule in ('gamma-gamma','delta-delta') and canon(w)==key
        stats['ann']+=1;choices.append((v,p,k))
    return choices,stats

def path_between(u,keyseq):
    # Reconstruct concrete IDs after meeting canonical graphs. Each requested
    # edge must be a legal native rewrite; choose the exact matching successor.
    pairs=[];rules=[];peak=len(u.agents)
    for key in keyseq:
        for p in u.active_pairs():
            v=fork(u);rule=v.rewrite(*p)
            if canon(v)==key:break
        else:raise AssertionError('missing native edge')
        pairs.append(p);rules.append(rule);u=v;peak=max(peak,len(u.agents))
    return u,pairs,rules,peak

def reverse_frontier(target,seed,depth=3,beam=16,ann_limit=32,bound=24):
    rng=random.Random(seed);root=canon(target);front={root:(target,[])};allpaths={};stats=Counter();layers=[]
    for d in range(1,depth+1):
        nxt={}
        for u,tail in front.values():
            cs,c=predecessor(u,rng,ann_limit,focus=False);stats.update(c)
            for v,p,k in cs:
                if len(v.agents)>bound:stats['population_omitted']+=1;continue
                if len(rooted(v,min(v.agents))[1])!=len(v.agents):stats['disconnected_omitted']+=1;continue
                chain=[canon(u)]+tail
                # keep path by (key,depth) to permit longer return lengths
                allpaths.setdefault(k,{})[d]=chain
                nxt.setdefault(k,(v,chain))
        vals=list(nxt.items());rng.shuffle(vals)
        # Favor an inverse commutation at the next layer, then fewer active pairs.
        vals.sort(key=lambda z:(not any(inverse_comm(z[1][0])),len(z[1][0].active_pairs())))
        front=dict(vals[:beam]);layers.append(dict(depth=d,generated=len(nxt),expanded_next=len(front),omitted=max(0,len(nxt)-beam)))
    return allpaths,dict(stats),layers

def audit_target(s,seed,depth=3,beam=8,ann_limit=24,forward_depth=13,bound=22,limit=120):
    t=fresh(s);root=canon(t);rev,stats,layers=reverse_frontier(t,seed,depth,beam,ann_limit,bound)
    # Layered forward search: don't collapse repeated canonical states at distinct depths.
    # Each meeting path includes actual inverse-generated edge(s).
    front={root:(t,[])};counts=Counter();returns={};witnesses={};over=False
    for d in range(forward_depth+1):
        nxt={}
        for k,(u,prefix) in front.items():
            counts['forward_states']+=1
            for rd,tail in (list(rev.get(k,{}).items())+([(0,[])] if k==root and d>=8 else [])):
                length=d+rd
                if length<8 or length%4:continue
                v,pairs,rules,peak=path_between(u,tail)
                assert canon(v)==root
                counts['meetings' if rd else 'direct_returns']+=1
                if length not in returns or (rd and not returns[length]['reverse']):
                    end,seq,rs,pk=path_between(t,prefix+tail);assert canon(end)==root
                    c=Counter(rs);assert c=={'gamma-delta':length//2,'gamma-gamma':length//4,'delta-delta':length//4}
                    m=mapping(t,end);assert m and verify_mapping(t,end,m)
                    returns[length]=dict(length=length,pairs=seq,rules=rs,peak=pk,terminal=end.state(),mapping=m,forward=d,reverse=rd)
            if d==forward_depth:continue
            for p in u.active_pairs():
                v=fork(u);v.rewrite(*p);counts['forward_edges']+=1
                if len(v.agents)>bound:counts['overflow_edges']+=1;continue
                h=canon(v)
                if h in nxt:continue
                if len(nxt)>=limit:counts['layer_omitted']+=1;continue
                nxt[h]=(v,prefix+[h])
        if not nxt:break
        front=nxt
    return dict(initial=t.state(),seed=seed,reverse_stats=stats,reverse_layers=layers,reverse_keys=len(rev),forward=dict(counts),returns=list(returns.values()))

def targets():
    rng=random.Random(101001);seen=set()
    def choose(rows,group,n,field='initial'):
        rows=list(rows);rng.shuffle(rows);i=0
        for r in rows:
            s=r[field];u=Universe.from_state(s);k=canon(u)
            if k in seen or len(rooted(u,min(u.agents))[1])!=len(u.agents):continue
            seen.add(k);yield group,s;i+=1
            if i==n:break
    d=json.load(open('g100_follow.json'))['rows']
    for group,status in [('G100_terminal','normal_form'),('G100_growth','directed_growth'),('G100_pump','one_color_pump')]:
        yield from choose([r for r in d if r['classification']['status']==status],group,12,'terminal')
    d=json.load(open('g100_linked_6_0.json'))['rows']
    for status in ('no_handoff','mixed_handoff','multiple_second'):
        yield from choose([r for r in d if r['status']==status],status,12)
    d=json.load(open('g094_general.json'))['cycle_entries'];yield from choose(d,'recurrence_control',12,'entry')

if __name__=='__main__':
    import sys
    lo=int(sys.argv[1]);hi=int(sys.argv[2]);out=[]
    for i,(group,s) in enumerate(targets()):
        if not lo<=i<hi:continue
        r=audit_target(s,101100+i);r.update(index=i,group=group);out.append(r)
        print(i,group,r['reverse_keys'],r['forward'],[(x['length'],x['reverse']) for x in r['returns']],flush=True)
    json.dump(out,open(f'g101_inverse_{lo}_{hi}.json','w'),separators=(',',':'))
