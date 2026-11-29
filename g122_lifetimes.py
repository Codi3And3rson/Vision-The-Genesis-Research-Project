"""General FIFO lifetime templates with multi-period delays and persistent scaffolds."""
from g121_extended import *
import random
from concurrent.futures import ProcessPoolExecutor

def lifetime(order,g,d,delays=None,scaffold=(),scaffold_perm=None):
    delays=delays or {};bp=[i for i,k in enumerate(order) if k=='M'];births={};consumes={}
    assert len(bp)==2*order.count('G')==2*order.count('D')
    for j,i in enumerate(bp):births[i]=[('d',2*j),('d',2*j+1),('g',2*j),('g',2*j+1)]
    for species,assignment in [('g',g),('d',d)]:
        slots=[i for i,k in enumerate(order) for _ in range(1 if k=='M' else 2 if k==species.upper() else 0)]
        assert sorted(assignment)==list(range(len(slots)))
        for i,b in zip(slots,assignment):consumes.setdefault(i,[]).append((species,b))
    born={s:i for i,ss in births.items() for s in ss};dead={s:i for i,ss in consumes.items() for s in ss}
    q={s:[] for s in born};n=1
    def kind(s):return 'gamma' if s[0]=='g' else 'delta'
    for s in sorted(q):
        for _ in range(int(dead[s]<=born[s])+delays.get(s,0)):q[s].append(n);n+=1
    fixed={}
    for k in scaffold:fixed[n]=k;n+=1
    start={s:list(v) for s,v in q.items()}
    def agents():return {**{a:kind(s) for s,v in q.items() for a in v},**fixed}
    stages=[agents()];events=[]
    for i,k in enumerate(order):
        p=tuple(q[s].pop(0) for s in consumes[i]);new=[]
        for s in births.get(i,[]):q[s].append(n);new.append(n);n+=1
        events.append((p,new));stages.append(agents())
    fi=list(fixed);perm=list(range(len(fi))) if scaffold_perm is None else scaffold_perm
    assert sorted(perm)==list(range(len(fi))) and all(fixed[a]==fixed[fi[j]] for a,j in zip(fi,perm))
    m={**{a:b for s in q for a,b in zip(start[s],q[s])},**{a:fi[j] for a,j in zip(fi,perm)}}
    assert len(stages[0])==len(stages[-1]);assert all(len(q[s])==len(start[s]) for s in q)
    return stages,events,m

def specs():
    base=read('g121_slots.json')['rows'];slots=list(product(('d','g'),range(4)));rng=random.Random(122001)
    for i,r in enumerate(base):
        if i%4 and r['unrestricted']!='sat':continue
        yield dict(group='two_period_one_slot',base=i,order=r['order'],g=r['g'],d=r['d'],delays=[[*slots[i%8],2]],scaffold=[])
        s,t=rng.sample(slots,2)
        yield dict(group='two_overlapping_slots',base=i,order=r['order'],g=r['g'],d=r['d'],delays=[[*s,1],[*t,1]],scaffold=[])
    for i,r in enumerate(base):
        if r['unrestricted']=='sat':
            for k in ('gamma','delta'):
                yield dict(group='persistent_scaffold',base=i,order=r['order'],g=r['g'],d=r['d'],delays=[],scaffold=[k])
    orders=[tuple('MMMMGGDD'),tuple('MGMDMGMD'),tuple('MMGDMMGD'),tuple('MMDGMDMG')]
    for i in range(64):
        order=orders[i%4];g=list(range(8));d=g.copy();rng.shuffle(g);rng.shuffle(d)
        for sp,a in [('G',g),('D',d)]:
            pos=0
            for k in order:
                if k=='M':pos+=1
                elif k==sp:a[pos:pos+2]=sorted(a[pos:pos+2]);pos+=2
        delay=[] if i%3==0 else [[rng.choice(('d','g')),rng.randrange(8),1]]
        yield dict(group='eight_event',base=None,order=order,g=g,d=d,delays=delay,scaffold=[])

def build(r):return lifetime(r['order'],r['g'],r['d'],{(s,b):v for s,b,v in r['delays']},r['scaffold'],r.get('scaffold_perm'))

def run(r):
    st,ev,m=build(r);s=Solver();status,model=s.run(*encode(st,ev,m,True),timeout=1800)
    out={**r,'status':status,'population':[len(a) for a in st]}
    if status=='sat':
        u=Universe(capacity=8192,fuel=1000000);u.agents=st[0].copy();u.next_id=max(u.agents,default=0)+1
        for x,y in combinations(ports(u.agents),2):
            if edge(0,x,y) in model:u.connect(x,y)
        u.validate();v=clone(u);trace=[];pops=[len(u.agents)];shed=[len(passive(u)[0])];cycles=[bool(mixed_cycle(u))]
        for i,(p,birth) in enumerate(ev):
            n=v.next_id;v.rewrite(*p);assert list(range(n,v.next_id))==birth and v.agents==st[i+1];trace.append(list(sorted(p)));pops.append(len(v.agents));shed.append(len(passive(v)[0]));cycles.append(bool(mixed_cycle(v)))
        assert verify_mapping(u,v,m) and not any(cycles)
        fair=set(u.active_pairs())<=set(map(tuple,trace));out['witness']=dict(initial=u.state(),trace=trace,mapping=m,population=pops,shedding=shed,fair=fair)
        if fair and not any(shed):
            t=transducer(u,trace);c=exact(phase_graph(t),t['weights']);out['compensation']=c
            if c['status']=='bounded':out['quotient']=quotient(u,limit=2048,bound=128)
    return out

def main():
    rows=[];stats=Counter()
    with ProcessPoolExecutor(max_workers=4) as pool:
        for i,r in enumerate(pool.map(run,specs(),chunksize=2)):
            rows.append(r);stats[r['group']+'_'+r['status']]+=1
            if i%24==23:print(i+1,dict(stats),flush=True)
    write('g122_lifetimes.json',dict(stats=dict(stats),rows=rows));print(dict(stats),flush=True)
if __name__=='__main__':main()
