"""Native all-species decoding and finite construction of construction machinery."""
import collections,json,random
from genesis_kernel import Universe, ARITY
from g182_research import tree,module,random_graph
from g181_research import attach,component,canonical_order
from g180_research import free,read,norm
from g064_recurrence import verify_mapping,rooted,mapping
from g183_research import chain

def quote3(orig):
    order=canonical_order(orig);n=len(order);assert n==len(orig.agents) and n%2==0 and not free(orig)
    q=Universe(capacity=100000,fuel=1000000);root,tips=tree(q,[None]*(13*n));rows={a:i for i,a in enumerate(order)};off={'gamma':0,'delta':3,'epsilon':6}
    def tip(a,p):return tips[13*rows[a]+off[orig.agents[a]]+p]
    for a,b in orig.wires.items():
        if a<b:q.connect(tip(*a),tip(*b))
    for i,a in enumerate(order):
        used=set(range(off[orig.agents[a]],off[orig.agents[a]]+ARITY[orig.agents[a]]+1));unused=[p for p in range(7) if p not in used]
        for j,p in enumerate(unused):q.connect(tips[13*i+p],tips[13*i+7+j])
        left=tips[13*i+7+len(unused):13*i+13]
        if left:q.connect(*left)
    assert free(q)==[root] and not q.active_pairs();return q,root[0],order

def context3(u,n):
    terms=[];groups=[]
    for _ in range(n):
        gp,mg=module(u,'gamma');dp,md=module(u,'delta');g=u.new_agent('gamma');e=u.new_agent('epsilon');cap=u.new_agent('epsilon');u.connect((g,0),(e,0));u.connect((g,2),(cap,0))
        terms+=gp+dp+[(g,1)]+[(u.new_agent('epsilon'),0) for _ in range(6)];groups.append((mg,md,(g,e,cap)))
    root,tips=tree(u,terms,True);assert not tips;return root[0],groups

def build(orig,seed=184001,copy=False,inner=None):
    n=len(orig.agents);E=sum(s=='epsilon' for s in orig.agents.values());q,r,order=quote3(orig)
    u=Universe(capacity=100000,fuel=1000000);ids=attach(u,q);r=ids[r];ctx,groups=context3(u,n)
    if copy:
        d=u.new_agent('delta');a=u.new_agent('delta');u.connect((a,0),(a,1));u.connect((r,0),(d,0));u.connect((d,1),(ctx,0));u.connect((d,2),(a,2))
    else:u.connect((r,0),(ctx,0))
    initial=u.state();trace=[];counts=collections.Counter();peak=len(u.agents);rng=random.Random(seed)
    def step(p):
        nonlocal peak
        rule=u.rewrite(*p);counts[rule]+=1;trace.append(list(p));peak=max(peak,len(u.agents));return rule
    def drain(pred):
        while True:
            ps=[p for p in u.active_pairs() if pred(p)]
            if not ps:return
            step(rng.choice(ps))
    archive=[]
    if copy:
        ctxids=set(u.agents)-set(ids.values())-{d,a};drain(lambda p:not set(p)&(ctxids|{a}));archive=rooted(u,a)[1];assert mapping(q,component(u,set(archive)-{a}))
    copy_steps=len(trace);assert copy_steps==(39*n//2-1 if copy else 0)
    candidates=[]
    for mg,md,me in groups:
        row=[]
        for g,d,kind,service,caps in (mg,md):
            start=u.next_id;before=len(trace);step((g,d));new=list(range(start,start+4));out=new[2] if kind=='gamma' else new[0];local=set(new+service+caps)-{out}
            while True:
                ps=[p for p in u.active_pairs() if set(p)<=local]
                if not ps:break
                at=u.next_id;step(ps[0]);local.update(range(at,u.next_id))
            assert not local.intersection(u.agents) and len(trace)-before==6;row.append(out)
        g,e,cap=me;at=u.next_id;step((g,e));step((at+1,cap));row.append(at);candidates.append(row)
    assert len(trace)-copy_steps==14*n
    protected=set(sum(candidates,[]));before=len(trace);drain(lambda p:not set(p)&protected);assert len(trace)-before==13*n-1+(n-E)
    archive_set=set(archive)
    drain(lambda p:any(u.agents[a]=='epsilon' for a in p) and not set(p)<=protected and not set(p)&archive_set)
    live=[a for a in sum(candidates,[]) if a in u.agents];assert len(live)==n and verify_mapping(orig,component(u,set(live)),dict(zip(order,live)))
    assert set(u.agents)==set(live)|archive_set and not set(live)&{a for a,_ in initial['agents']}
    assert len(initial['agents'])==49*n-2+2*copy and len(trace)==32*n+E-1+copy_steps,(len(trace),n,E,copy_steps)
    first_final=u.state();construct_steps=len(trace);stage={}
    if inner is not None:
        ref=Universe.from_state(inner['initial']);m=dict(zip(order,live));origids=set(m.values())
        for a,b in inner['trace']:
            start=ref.next_id;at=u.next_id;rule=ref.rewrite(a,b);assert step((m[a],m[b]))==rule and ref.next_id-start==u.next_id-at
            for x,y in zip(range(start,ref.next_id),range(at,u.next_id)):m[x]=y
        live2={m[a] for a in ref.agents};assert verify_mapping(ref,component(u,live2),{a:m[a] for a in ref.agents}) and ref.state()==inner['final']
        target=Universe.from_state(inner['original']);outsets=[]
        for out in inner['outputs']:
            actual=[m[a] for a in out];assert verify_mapping(target,component(u,set(actual)),dict(zip(canonical_order(target),actual)));outsets.append(actual)
        stage=dict(inner_steps=len(inner['trace']),outputs=outsets,inner_archive=[m[a] for a in inner['archive_ids']],all_output_agents_newborn=not bool(set(sum(outsets,[]))&origids))
    assert not free(u)
    return dict(n=n,epsilon=E,copy=copy,seed=seed,initial=initial,trace=trace,first_final=first_final,construct_steps=construct_steps,copy_steps=copy_steps,output=live,archive=archive,original=orig.state(),stage=stage,final=u.state(),rules=dict(counts),peak=peak)

def random3(n,rng):
    while True:
        u=Universe(capacity=100000,fuel=1000000);ids=[u.new_agent(rng.choice(tuple(ARITY))) for _ in range(n)];ports=[(a,p) for a in ids for p in range(ARITY[u.agents[a]]+1)];rng.shuffle(ports)
        for a,b in zip(ports[::2],ports[1::2]):u.connect(a,b)
        if len(rooted(u,ids[0])[1])==n:return u

def run():
    rng=random.Random(184001);rows=[];nested=[]
    for n in (2,4,6,10,14):
        for k in range(3):
            orig=random3(n,rng);z=build(orig,184100+n*10+k,copy=k==2);rows.append(z);print('codec',n,k,z['construct_steps'],flush=True)
    for m in (1,2):
        target=random_graph(2,rng);ref=chain(target,m,184200+m);machine=Universe.from_state(ref['initial']);z=build(machine,184300+m,copy=False,inner=ref);nested.append(dict(reference=ref,outer=z));print('nested',m,z['n'],z['construct_steps'],len(z['trace']),flush=True)
    return dict(rows=rows,nested=nested)
if __name__=='__main__':
    z=run();open('g184_results.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
