"""Inverse daughter-port constraints: exact partition and local ann pairing.
Necessary conditions only. Missing ports are not assumed free.
"""
from g156_skeleton import *
from g156_lineage import obligations
from functools import lru_cache

# A surviving auxiliary attached to a consumed sibling marks the exact sibling port.
def marks(g,j):
    return {i+1 if j>=2 else i-1:(a,j-1 if i<2 else j+1) for i,a in g.items() if (i<2)!=(j<2)}

def compatible(d,sp,a,b):
    return all(d.wires.get(x)==b[k] for i,x in a.items() if (k:=3-i if sp=='gamma' else i) in b)

def max_pairs(d,sp,aa):
    n=len(aa);adj=[sum(1<<j for j,b in enumerate(aa) if j!=i and compatible(d,sp,a,b)) for i,a in enumerate(aa)]
    @lru_cache(None)
    def f(mask):
        if not mask:return 0
        x=mask&-mask;i=x.bit_length()-1;r=mask^x;z=f(r);q=r&adj[i]
        while q:
            y=q&-q;q^=y;z=max(z,1+f(r^y))
        return z
    return f((1<<n)-1)

def check(d,part,M,stats):
    pop=collections.Counter(d.agents.values());budget={s:(M-pop[s])//2 for s in ('gamma','delta')};owner={a:(i,j) for i,g in enumerate(part) for j,a in g.items()};forced=collections.defaultdict(list);optional=[]
    for i,g in enumerate(part):
        for j,o in obligations(d,g).items():
            sp=typ((i,j));m=marks(g,j);expected=[(owner[a],k) for k,a in o['expected'].items()]
            dest={x[0][0] for x in expected};valid=not o['forced_ann'] and len(dest)==1 and i not in dest and all(x[0][1]==x[1] for x in expected)
            if valid:optional.append((i,sp,next(iter(dest)),m))
            else:forced[sp].append(m)
    stats['partition_checks']+=1
    if any(len(forced[s])>2*budget[s] for s in budget):stats['forced_slot_rejections']+=1;return False
    if any(len(forced[s])-max_pairs(d,s,forced[s])>budget[s] for s in budget):stats['ann_pair_rejections']+=1;return False
    # If compatible forced ann pairs cannot accommodate all optional slots, choose
    # mixed destinations with unique input species and acyclic birth dependencies.
    used=set();arcs=collections.defaultdict(set)
    def reaches(a,b):
        if a==b:return True
        return any(reaches(x,b) for x in arcs[a])
    def rec(k):
        if k==len(optional):
            stats['assignment_checks']+=1
            return all(len(forced[s])-max_pairs(d,s,forced[s])<=budget[s] for s in budget)
        i,s,t,m=optional[k]
        if (s,t) not in used and not reaches(t,i):
            used.add((s,t));had=t in arcs[i];arcs[i].add(t)
            ok=rec(k+1);used.remove((s,t))
            if not had:arcs[i].remove(t)
            if ok:return True
        forced[s].append(m)
        ok=len(forced[s])<=2*budget[s] and rec(k+1)
        forced[s].pop();return ok
    ok=rec(0);stats['admitted' if ok else 'mixed_assignment_rejections']+=1;return ok

def scan(d,M,limit=None):
    ids=sorted(d.agents);bits={a:1<<i for i,a in enumerate(ids)};opts=collections.defaultdict(list);pop=collections.Counter(d.agents.values());cap=(M-pop['gamma'],M-pop['delta']);stats=collections.Counter();examples=[]
    for g in daughter_groups(d):
        b=sum(bits[a] for a in g.values());ob=obligations(d,g);a=sum(v['forced_ann'] and j>=2 for j,v in ob.items());c=sum(v['forced_ann'] and j<2 for j,v in ob.items());opts[b&-b].append((b,g,a,c))
    @lru_cache(None)
    def count(mask,n,a,c):
        if not mask:return 1
        if n<=0:return 0
        return sum(count(mask^b,n-1,a-x,c-y) for b,g,x,y in opts[mask&-mask] if b&mask==b and x<=a and y<=c)
    full=(1<<len(ids))-1;total=count(full,M,*cap)
    def rec(mask,n,a,c,path):
        if limit is not None and stats['partition_checks']>=limit:return
        if not mask:
            if check(d,path,M,stats) and len(examples)<1000:examples.append(path.copy())
            return
        for b,g,x,y in opts[mask&-mask]:
            if b&mask==b and x<=a and y<=c and count(mask^b,n-1,a-x,c-y):rec(mask^b,n-1,a-x,c-y,path+[g])
            if limit is not None and stats['partition_checks']>=limit:return
    rec(full,M,*cap,[])
    return dict(M=M,prior_admissible=total,exhaustive=stats['partition_checks']==total,stats=dict(stats),examples=examples)

if __name__=='__main__':
    rows=load('g136_cores.json')['rows'];r=rows[0];z=scan(clone(r['min_state']),14,200000);dump('g157_inverse.json',dict(rows=[dict(id=r['id'],**z)]));print(r['id'],z['stats'])
    r=rows[2];d=clone(r['min_state']);out=[]
    for M,cap in ((12,None),(14,30000)):
        z=scan(d,M,cap);out.append(dict(id=r['id'],**z));print(r['id'],M,z['stats'],flush=True)
    dump('g157_264.json',dict(rows=out))
