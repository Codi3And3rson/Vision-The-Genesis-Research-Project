"""Relaxed inverse lower bound when daughter inherits older agents."""
from g157_inverse import *
def older(d,M):
    ids=sorted(d.agents);bits={a:1<<i for i,a in enumerate(ids)};opts=collections.defaultdict(set);pop=collections.Counter(d.agents.values());cap=(M-pop['gamma'],M-pop['delta']);assert min(cap)>=0 and all(x%2==0 for x in cap)
    for g in daughter_groups(d):
        b=sum(bits[a] for a in g.values());ob=obligations(d,g);a=sum(v['forced_ann'] and j>=2 for j,v in ob.items());c=sum(v['forced_ann'] and j<2 for j,v in ob.items());opts[b&-b].add((b,a,c))
    @lru_cache(None)
    def f(mask,n,a,c):
        if not mask:return 0
        q=mask&-mask;z=1+f(mask^q,n,a,c)
        if n:
            for b,x,y in opts[q]:
                if b&mask==b and x<=a and y<=c:z=min(z,f(mask^b,n-1,a-x,c-y))
        return z
    k=f((1<<len(ids))-1,M,*cap);return dict(M=M,events=2*M-len(ids)//2,minimum_older_relaxed=k,states=f.cache_info().currsize)
if __name__=='__main__':
    rows=[]
    for r in load('g136_cores.json')['rows']:
        d=clone(r['min_state']);p=collections.Counter(d.agents.values());lo=max(p.values());hi=12 if r['id']=='264' else 14;z=[older(d,M) for M in range(lo,hi+1,2)];rows.append(dict(id=r['id'],rows=z));print(r['id'],z,flush=True)
    dump('g157_older.json',dict(rows=rows))
