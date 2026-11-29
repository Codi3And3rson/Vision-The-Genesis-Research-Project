"""Native indexed-record routing, species-bit readout, and embedded controller relay.
All graph construction precedes the first native rewrite. Observers never modify live nets.
"""
import json,random,collections
from genesis_kernel import Universe, ARITY
from g064_recurrence import rooted,canon,mapping,verify_mapping,matchings
from g180_research import quote,free,read,norm,continuation
from g179_copy import payload,random_payload


def attach(u,v):
    ids={a:u.new_agent(s) for a,s in v.agents.items()}
    for a,b in v.wires.items():
        if a<b:u.connect((ids[a[0]],a[1]),(ids[b[0]],b[1]))
    return ids

def component(u,ids):
    s=u.state();s['agents']=[r for r in s['agents'] if r[0] in ids];s['wires']=[r for r in s['wires'] if r[0][0] in ids and r[1][0] in ids];return Universe.from_state(s)

def anchor(u):
    a=u.new_agent('delta');u.connect((a,0),(a,1));return a

def context(u,kinds,flags=False):
    """Same indexed router for every graph of this size. Only scaffold types vary in typed mode."""
    outputs=[u.new_agent(s) for s in kinds];readouts=[]
    def g():return u.new_agent('gamma')
    def link(a,p,b):u.connect((a,p),(b,0))
    tail=u.new_agent('epsilon')
    for a in reversed(outputs):
        spine,record,t,w=[g() for _ in range(4)]
        link(spine,1,tail);link(spine,2,record);link(record,1,t)
        u.connect((t,2),(a,0));link(t,1,w)
        u.connect((w,2),(a,1));u.connect((w,1),(a,2))
        if flags:
            m=g();x,y=anchor(u),anchor(u);u.connect((m,1),(x,2));u.connect((m,2),(y,2));readouts.append((a,x,y))
        else:m=u.new_agent('epsilon')
        link(record,2,m);tail=spine
    return tail,outputs,readouts

def canonical_order(u):return min((rooted(u,a) for a in u.agents),key=lambda x:x[0])[1]

def execute(u,protected,policy,rng,trace,counts,forbid=()):
    forbidden=set(forbid)
    for _ in range(20000):
        ps=[p for p in u.active_pairs() if not set(p)&protected and not set(p)&forbidden]
        if not ps:break
        p=ps[0] if policy=='min' else ps[-1] if policy=='max' else rng.choice(ps)
        counts[u.rewrite(*p)]+=1;trace.append(p)
    else:raise AssertionError('step cap')

def verify_outputs(u,orig,outputs,flags):
    order=canonical_order(orig);m=dict(zip(order,outputs));z=component(u,set(outputs));assert not free(z)
    assert {((m[a],p),(m[b],q)) for (a,p),(b,q) in orig.wires.items()}==set(z.wires.items())
    if flags:assert set(z.agents.values())=={'gamma'}
    else:assert verify_mapping(orig,z,m)
    return z,m

def routing(orig,policy,seed,mode='typed',copies=1,keep=False):
    q,r=quote(orig);u=Universe(capacity=10000,fuel=1000000);ids=attach(u,q);r=ids[r];order=canonical_order(orig);kinds=[orig.agents[a] for a in order];contexts=[];protected=set();router=set()
    for _ in range(copies):
        start=set(u.agents);c,outs,flags=context(u,kinds if mode=='typed' else ['gamma']*len(kinds),mode=='flags');contexts.append((c,outs,flags));p=set(outs)|{x for _,a,b in flags for x in (a,b)};protected|=p;router|=set(u.agents)-start-p
    if copies==1:u.connect((r,0),(contexts[0][0],0))
    elif copies==2:
        d=u.new_agent('delta');u.connect((r,0),(d,0))
        for i,(c,_,_) in enumerate(contexts,1):u.connect((d,i),(c,0))
    else:raise ValueError(copies)
    initial=u.state();assert not free(u);rng=random.Random(seed);trace=[];counts=collections.Counter()
    if copies==2:execute(u,protected,policy,rng,trace,counts,router)
    copy_steps=len(trace);copy_rules=dict(counts)
    execute(u,protected,policy,rng,trace,counts)
    assert all(set(p)<=protected for p in u.active_pairs())
    extras=set(u.agents)-protected;flag_eps=set();results=[]
    for c,outs,flags in contexts:
        z,m=verify_outputs(u,orig,outs,mode=='flags');results.append(z.state())
        for a,x,y in flags:
            bit=kinds[outs.index(a)]=='delta'
            if bit:assert u.wires[x,2]==(y,2)
            else:
                for h in (x,y):
                    b,p=u.wires[h,2];assert p==0 and u.agents[b]=='epsilon';flag_eps.add(b)
    assert extras==flag_eps and not free(u)
    n=len(kinds);d=kinds.count('delta')
    expected=5*n+1+(d if mode=='typed' else 0)
    assert len(trace)-copy_steps==copies*expected,(len(trace),copy_steps,n,d,mode)
    row=dict(mode=mode,copies=copies,n=n,d=d,seed=seed,policy=policy,copy_steps=copy_steps,decode_steps=len(trace)-copy_steps,copy_rules=copy_rules,rules=dict(counts),flags=len(protected)-copies*n,outputs=results)
    if keep:row.update(initial=initial,trace=trace,final=u.state(),contexts=contexts)
    return row

def relay(seed,n,m,policy,keep=False):
    """Closed mixed pair routes two independently copied inputs through collectors to inert anchors."""
    rng=random.Random(seed);u=Universe(capacity=10000,fuel=1000000);g=u.new_agent('gamma');d=u.new_agent('delta');u.connect((g,0),(d,0));codes=[];sinks=[];copies=[]
    for i,k in enumerate((n,m),1):
        v,r=payload(*random_payload(rng,k));codes.append(rooted(v,r)[0]);ids=attach(u,v);u.connect((g,i),(ids[r],0));copies.append((len(v.agents),sum(s=='gamma' for s in v.agents.values()),len(v.wires)//2))
    for j in (1,2):
        c=u.new_agent('gamma');u.connect((d,j),(c,0));ss=[anchor(u),anchor(u)];sinks.append(ss)
        for i,a in enumerate(ss,1):u.connect((c,i),(a,2))
    initial=u.state();assert not free(u);trace=[];counts=collections.Counter();u.rewrite(g,d);trace.append((g,d));counts['gamma-delta']+=1
    born=[a for a in u.agents if a>=initial['next_id'] and u.agents[a]=='delta'];assert len(born)==2 and all(any(a in p for p in u.active_pairs()) for a in born)
    execute(u,set(sum(sinks,[])),policy,rng,trace,counts)
    assert not free(u) and not u.active_pairs() and not set(born)&set(u.agents)
    seen=set()
    for ss in sinks:
        for i,a in enumerate(reversed(ss)):
            ids=set(rooted(u,a)[1]);assert not seen&ids;seen|=ids;z=component(u,ids-{a});r,p=u.wires[a,2];assert p==0 and rooted(z,r)[0]==codes[i]
    assert seen==set(u.agents)
    # one birth, two collector annihilations, each payload copy cost = agents + feedback pairs
    expected=3+sum(len(code)+sum(1 for i,row in enumerate(code) for p,b in enumerate(row[1:]) if p>0 and b[1]>0 and (i,p)<b) for code in codes)
    assert len(trace)==expected,(len(trace),expected)
    row=dict(seed=seed,n=n,m=m,policy=policy,steps=len(trace),rules=dict(counts),born_copiers=2,outputs=4,final_agents=len(u.agents),initial_agents=len(initial['agents']))
    if keep:row.update(initial=initial,trace=trace,final=u.state(),sinks=sinks)
    return row

def run():
    rows=[];relay_rows=[];stats=collections.Counter();rng=random.Random(181001)
    items=read('g174_daughters.json')['rows'];sources=[(x['label'],Universe.from_state(x['root']),x) for x in items]
    # additional arbitrary connected closed binary graphs; no renewal claim
    for n in (2,4,6,8,10,20):
        for j in range(4):
            while True:
                u=Universe(capacity=10000,fuel=1000000);ids=[u.new_agent(rng.choice(('gamma','delta'))) for _ in range(n)];ports=[(a,p) for a in ids for p in range(3)];rng.shuffle(ports)
                for i in range(0,len(ports),2):u.connect(ports[i],ports[i+1])
                if len(rooted(u,ids[0])[1])==n:break
            sources.append((f'random-{n}-{j}',u,None))
    for label,orig,item in sources:
        for mode in ('typed','flags'):
            for policy in ('min','max','random'):
                copies=2 if item and policy=='random' else 1
                row=routing(orig,policy,rng.randrange(10**8),mode,copies,keep=bool(item and policy=='random'));row['label']=label
                if item and mode=='typed':
                    for z in row['outputs']:
                        out=continuation(orig,Universe.from_state(z),item['trace']);assert item['inherited_bounds'][0]<=out['range'][0]<=out['range'][1]<=item['inherited_bounds'][1];stats['continuation_steps']+=out['steps']
                stats.update(trials=1,copy_steps=row['copy_steps'],decode_steps=row['decode_steps'],typed_outputs=copies*(mode=='typed'),flag_outputs=copies*(mode=='flags'),species_flags=copies*len(orig.agents)*(mode=='flags'))
                rows.append(row)
    for n,m in ((0,0),(1,2),(3,4),(6,12),(12,24),(24,48)):
        for policy in ('min','max','random'):
            for j in range(3):relay_rows.append(relay(rng.randrange(10**8),n,m,policy,keep=j==0))
    return dict(stats=dict(stats),rows=rows,relay=dict(trials=len(relay_rows),steps=sum(r['steps'] for r in relay_rows),outputs=sum(r['outputs'] for r in relay_rows),rows=relay_rows),native_species_instantiation=False,controller_renewal=False,exact_reproduction=False)
if __name__=='__main__':
    z=run();open('g181_results.json','w').write(json.dumps(z,separators=(',',':'))+'\n');print(z['stats']);print({k:v for k,v in z['relay'].items() if k!='rows'})
