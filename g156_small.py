"""Small productive skeleton synthesis, not restricted to known daughter topology.
Exact closed parent, full initial turnover; output slots from native mixed births.
"""
from g156_skeleton import *
from g064_recurrence import matchings,canon
from g095_cycle_growth import directed_cycle

def random_specs():
    rng=random.Random(156002)
    # Exact M=2 for 2-agent same-species output, fix equal-species ann orientation
    for sp in ('gamma','delta'):
        other='delta' if sp=='gamma' else 'gamma';A=other[0].upper()
        for order in ('MM'+A,'M'+A+'M',A+'MM'):
            bp=[i for i,k in enumerate(order) if k=='M'];slots={s:[(i,j) for i in bp for j in range(4) if typ((i,j))==s] for s in ('gamma','delta')}
            for out in itertools.combinations(slots[sp],2):
                for c in itertools.permutations([s for s in slots[sp] if s not in out]):
                    for d in itertools.permutations(slots[other]):
                        yield dict(order=order,assign={sp:c,other:d},out=list(out),group='exhaustive_M2')
    for M,ng,nd,n in ((3,1,1,16000),(3,3,1,8000),(3,1,3,8000),(4,2,2,12000),(4,4,2,6000),(4,2,4,6000),(5,3,3,6000),(6,4,4,6000)):
        A=(M-ng)//2;B=(M-nd)//2
        for j in range(n):
            order=list('M'*M+'G'*A+'D'*B)
            if j%3==0:rng.shuffle(order)
            elif j%3==1:order=list('G'*A+'D'*B+'M'*M)
            bp=[i for i,k in enumerate(order) if k=='M'];slots={s:[(i,j) for i in bp for j in range(4) if typ((i,j))==s] for s in ('gamma','delta')};out=rng.sample(slots['gamma'],ng)+rng.sample(slots['delta'],nd);assign={s:[x for x in slots[s] if x not in out] for s in slots}
            for a in assign.values():rng.shuffle(a)
            yield dict(order=order,assign=assign,out=out,group=f'M{M}_{ng}_{nd}')

def exact_complete(st,ev,m,o,known,limit=12):
    w={tuple(x):tuple(y) for x,y in known};w.update({y:x for x,y in list(w.items())});missing=[(a,i) for a in st[0] for i in range(3) if (a,i) not in w];c=collections.Counter();z=[]
    if len(missing)>limit:return [],{'unresolved_ports':len(missing)}
    for links in matchings(missing,False):
        c['completions']+=1;u=Universe(capacity=8192,fuel=1000000,agents=st[0].copy(),next_id=max(st[0],default=0)+1,wires=w.copy())
        for x,y in links:u.connect(x,y)
        if len(components(u))!=1:continue
        c['connected']+=1;v=clone(u);trace=[]
        for p,ids in ev:
            if pair(*p) not in v.active_pairs():break
            n=v.next_id;v.rewrite(*p);assert list(range(n,v.next_id))==ids;trace.append(p);c['native_steps']+=1
        if len(trace)!=len(ev):continue
        c['legal']+=1;D=set(o.values());P=set(m.values())
        if any(a in D and b in P for (a,i),(b,j) in v.wires.items()):continue
        if not verify_mapping(u,sub(v,P),m):continue
        c['productive']+=1;daughter=sub(v,D);z.append(dict(status='native_witness',initial=u.state(),trace=trace,final=v.state(),mapping=m,daughter_mapping=o,daughter=daughter.state(),active=len(daughter.active_pairs()),mixed_cycle=directed_cycle(daughter)))
    return z,dict(c)

def run():
    stats=collections.defaultdict(collections.Counter);examples={};seen=set();witnesses=[];partial=[]
    for i,s in enumerate(random_specs()):
        c=stats[s['group']];c['skeletons']+=1;st,ev,m,o=build(s['order'],s['assign']);assert set(o)==set(s['out']);o={j:a for j,a in enumerate(o.values())};r=solve(st,ev,m,o,None);k=r['status'];c[k]+=1;c.update(r['stats']);examples.setdefault(k,dict(spec=s,result=r))
        if k=='partial_fixed_point':
            zs,cs=exact_complete(st,ev,m,o,r['known']);c.update(cs)
            if cs.get('unresolved_ports'):partial.append(dict(spec=s,result=r))
        elif k=='native_witness':zs=[r]
        else:zs=[]
        for z in zs:
            u=clone(z['initial']);d=sub(clone(z['final']),set(z['daughter_mapping'].values()));key=(canon(u),canon(d))
            if key in seen:continue
            seen.add(key);z.update(spec=s,daughter=d.state(),active=len(d.active_pairs()),mixed_cycle=directed_cycle(d));witnesses.append(z);print('WITNESS',len(witnesses),s['group'],len(u.agents),len(d.agents),z['active'],flush=True)
        if (i+1)%5000==0:print(i+1,{k:dict(v) for k,v in stats.items()},flush=True)
    dump('g156_small.json',dict(stats={k:dict(v) for k,v in stats.items()},examples=examples,witnesses=witnesses,partial=partial));print('FINAL',len(witnesses),len(partial),{k:dict(v) for k,v in stats.items()},flush=True)
if __name__=='__main__':run()
