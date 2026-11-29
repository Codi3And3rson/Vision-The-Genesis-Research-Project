"""Build productive lifetime candidates from explicit inverse ann partners."""
from g157_inverse import *
from g156_alt import alt_solve

def allocation(d,part,M,rng):
    part=[{int(j):a for j,a in g.items()} for g in part];pop=collections.Counter(d.agents.values());budget={s:(M-pop[s])//2 for s in ('gamma','delta')};owner={a:(i,j) for i,g in enumerate(part) for j,a in g.items()};forced=collections.defaultdict(list);optional=[]
    for i,g in enumerate(part):
        for j,o in obligations(d,g).items():
            sp=typ((i,j));m=marks(g,j);expected=[(owner[a],k) for k,a in o['expected'].items()];dest={x[0][0] for x in expected};valid=not o['forced_ann'] and len(dest)==1 and i not in dest and all(x[0][1]==x[1] for x in expected)
            if valid:optional.append(((i,j),sp,next(iter(dest)),m))
            else:forced[sp].append(((i,j),m))
    used={};arcs=collections.defaultdict(set)
    def reaches(a,b):return a==b or any(reaches(x,b) for x in arcs[a])
    def choose(k):
        if any(len(forced[s])-max_pairs(d,s,[x[1] for x in forced[s]])>budget[s] for s in budget):return None
        if k==len(optional):return ({s:list(v) for s,v in forced.items()},dict(used))
        slot,s,t,m=optional[k];i=slot[0];choices=[0,1];rng.shuffle(choices)
        for c in choices:
            if c==0:
                if (s,t) in used or reaches(t,i):continue
                used[s,t]=slot;had=t in arcs[i];arcs[i].add(t);z=choose(k+1);del used[s,t]
                if not had:arcs[i].remove(t)
            else:
                forced[s].append((slot,m));z=choose(k+1);forced[s].pop()
            if z is not None:return z
        return None
    result=choose(0)
    if result is None:return None
    force,mixed=result;events={i:'M' for i in range(M)};deps=collections.defaultdict(set);cons=collections.defaultdict(list);allpairs=[];next_event=M
    for (sp,t),slot in mixed.items():cons[t].append(slot);deps[t].add(slot[0])
    for sp in ('gamma','delta'):
        fs=force.get(sp,[]);rng.shuffle(fs);n=len(fs)
        def match(mask):
            if not mask:return []
            x=mask&-mask;i=x.bit_length()-1;rem=mask^x;choices=[match(rem)]
            for j in range(n):
                if rem>>j&1 and compatible(d,sp,fs[i][1],fs[j][1]):choices.append([(i,j)]+match(rem^(1<<j)))
            return max(choices,key=len)
        pairs=match((1<<n)-1);paired={x for p in pairs for x in p};fixed=[(fs[i][0],fs[j][0]) for i,j in pairs];single=[fs[i][0] for i in range(n) if i not in paired];reserved={a for a,m in fs}|{v for (s,t),v in mixed.items() if s==sp};pool=[(i,j) for i in range(M) for j in range(4) if typ((i,j))==sp and (i,j) not in reserved and (i,j) not in owner.values()];rng.shuffle(pool)
        fixed.extend((a,pool.pop()) for a in single)
        while len(fixed)<budget[sp]:fixed.append((pool.pop(),pool.pop()))
        for p in fixed:
            e=next_event;next_event+=1;events[e]=sp[0].upper();cons[e]=list(p);deps[e].update(x[0] for x in p if x in reserved);allpairs.append(p)
        for t in range(M):
            if (sp,t) not in mixed:cons[t].append(pool.pop())
        assert not pool
    order=[];remaining=set(events)
    while remaining:
        ready=sorted(x for x in remaining if deps[x].isdisjoint(remaining));assert ready
        e=rng.choice(ready);remaining.remove(e);order.append(e)
    ix={e:i for i,e in enumerate(order)};kinds=[events[e] for e in order];assign={s:[] for s in ('gamma','delta')}
    for e in order:
        for i,j in cons[e]:assign[typ((i,j))].append((ix[i],j))
    dm={a:(ix[i],j) for a,(i,j) in owner.items()};return kinds,assign,dm

def run():
    rng=random.Random(157031);r=load('g136_cores.json')['rows'][2];d=clone(r['min_state']);results=[];stats=collections.Counter();examples={}
    for row in load('g157_264.json')['rows']:
        if not row['examples']:continue
        M=row['M'];c=collections.Counter()
        for j in range(1000):
            part=rng.choice(row['examples'][:10]);z=allocation(d,part,M,rng);assert z is not None
            order,a,dm=z;st,ev,m,o=build(order,a);out={x:o[s] for x,s in dm.items()};res=solve(st,ev,m,out,d);c[res['status']]+=1;c.update(res['stats']);assert alt_solve(st,ev,m,out,d)==res['status'];c['independent_rechecks']+=1;examples.setdefault(res['status'],dict(M=M,order=order,assign=a,daughter_slots=dm,result=res))
            if not res['status'].startswith('contradiction'):results.append(dict(M=M,order=order,assign=a,daughter_slots=dm,result=res))
        stats.update(c);print(M,dict(c),flush=True)
    return dict(stats=dict(stats),examples=examples,noncontradictions=results)
if __name__=='__main__':dump('g157_directed.json',run())
