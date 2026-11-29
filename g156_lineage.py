"""Exact daughter birth partition / principal-trapping constraints.
If an output survivor's auxiliary is attached to a mixed-consumed sibling,
the newborn principal attached there is permanently trapped and must itself
be an output agent. Annihilation capacity gives stronger event lower bounds.
"""
from g156_skeleton import *
from g156_closure import mandatory

def obligations(d,group):
    out={};g=group
    for j in range(4):
        if j in g:continue
        neighbors=[i for i in g if (i<2)!=(j<2)]
        if not neighbors:continue
        expected={};forced_ann=False
        for i in neighbors:
            port=j-1 if i<2 else j+1
            mate=d.wires.get((g[i],port))
            # A mixed consumption transfers this edge to the principal of a
            # newborn with the survivor's own species and the same birth index.
            if mate is None or mate[1]!=0 or d.agents[mate[0]]!=d.agents[g[i]]:forced_ann=True
            else:expected[i]=mate[0]
        out[j]=dict(forced_ann=forced_ann,expected=expected)
    return out

def frontier(d,groups):
    ids=sorted(d.agents);bit={a:1<<i for i,a in enumerate(ids)};options=collections.defaultdict(dict)
    for g in groups:
        b=sum(bit[a] for a in g.values());ob=obligations(d,g);fg=sum(z['forced_ann'] and j>=2 for j,z in ob.items());fd=sum(z['forced_ann'] and j<2 for j,z in ob.items());key=(b,fg,fd)
        for a in g.values():options[bit[a]].setdefault(key,g)
    memo={0:{(0,0,0):[]}}
    def rec(k):
        if k in memo:return memo[k]
        out={};b=k&-k
        for (s,fg,fd),g in options[b].items():
            if s&k!=s:continue
            for (m,a,c),path in rec(k^s).items():out.setdefault((m+1,a+fg,c+fd),[g]+path)
        # Pareto-minimal resource vectors; monotone nonnegative objective.
        keys=sorted(out);minimal={}
        for x in keys:
            if any(all(a<=b for a,b in zip(y,x)) for y in minimal):continue
            minimal[x]=out[x]
        memo[k]=minimal;return minimal
    z=rec((1<<len(ids))-1);pop=collections.Counter(d.agents.values());G=pop['gamma'];D=pop['delta'];assert G%2==D%2
    def cost(v):
        m,fg,fd=v;M=max(m,G+fg,D+fd)
        if (M-G)%2:M+=1
        while M-(G+D)//2<1:M+=2
        return (2*M-(G+D)//2,M)
    v=min(z,key=cost);M=cost(v)[1]
    return dict(pareto=[dict(birth_groups=x[0],gamma_ann_slots=x[1],delta_ann_slots=x[2],partition=z[x]) for x in sorted(z)],minimum_mixed=M,minimum_events=cost(v)[0],selected=list(v),dp_states=len(memo))

def admissible(d,dm,order,assign):
    out={s:a for a,s in dm.items()};by=collections.defaultdict(dict)
    for (i,j),a in out.items():by[i][j]=a
    dead={}
    for sp,a in assign.items():
        consumers=[i for i,k in enumerate(order) for _ in range(1 if k=='M' else 2 if k==sp[0].upper() else 0)];dead.update(zip(map(tuple,a),consumers))
    for i,g in by.items():
        for j,v in obligations(d,g).items():
            t=dead[(i,j)]
            if t<=i:return False
            if order[t]=='M':
                if v['forced_ann'] or any(out.get((t,k))!=a for k,a in v['expected'].items()):return False
    return True

def constrained(order,dm,d,rng):
    out={s:a for a,s in dm.items()};by=collections.defaultdict(dict)
    for (i,j),a in out.items():by[i][j]=a
    must={(i,j):v for i,g in by.items() for j,v in obligations(d,g).items()};bp=[i for i,k in enumerate(order) if k=='M'];assign={}
    for sp in ('gamma','delta'):
        consumers=[i for i,k in enumerate(order) for _ in range(1 if k=='M' else 2 if k==sp[0].upper() else 0)];slots=[(i,j) for i in bp for j in range(4) if typ((i,j))==sp and (i,j) not in out];assert len(slots)==len(consumers)
        opts={}
        for s in slots:
            if s not in must:continue
            v=must[s];opts[s]=[j for j,t in enumerate(consumers) if t>s[0] and (order[t]!='M' or (not v['forced_ann'] and all(out.get((t,k))==a for k,a in v['expected'].items())))];rng.shuffle(opts[s])
        # exact augmenting-path matching (mandatory constrained slots only)
        who={}
        def aug(s,seen):
            for j in opts[s]:
                if j in seen:continue
                seen.add(j)
                if j not in who or aug(who[j],seen):who[j]=s;return True
            return False
        if any(not aug(s,set()) for s in sorted(opts,key=lambda x:len(opts[x]))):return None
        a=[None]*len(slots)
        for j,s in who.items():a[j]=s
        rest=[s for s in slots if s not in must];rng.shuffle(rest)
        for j,s in zip([j for j in range(len(a)) if a[j] is None],rest):a[j]=s
        assign[sp]=a
    return assign

def run():
    rng=random.Random(156019);stats=collections.defaultdict(collections.Counter);bounds=[];examples={};rows=[]
    for r in load('g136_cores.json')['rows']:
        d=clone(r['min_state']);gs=daughter_groups(d);z=frontier(d,gs);bounds.append(dict(id=r['id'],**z));print('BOUND',r['id'],z['minimum_mixed'],z['minimum_events'],z['selected'],len(z['pareto']),flush=True)
        pop=collections.Counter(d.agents.values());G=pop['gamma'];D=pop['delta'];c=stats[r['id']]
        for M in (z['minimum_mixed'],z['minimum_mixed']+2,z['minimum_mixed']+4,z['minimum_mixed']+6):
            A=(M-G)//2;B=(M-D)//2
            for j in range(1800):
                order=list('M'*M+'G'*A+'D'*B)
                if j%3==0:rng.shuffle(order)
                elif j%3==1:order=list('M'*M+'D'*B+'G'*A)
                part=partition_random(d,gs,rng,M);c['proposals']+=1
                if part is None:c['partition_failed']+=1;continue
                bp=[i for i,k in enumerate(order) if k=='M'];dm={a:(t,k) for t,g in zip(rng.sample(bp,len(part)),part) for k,a in g.items()};a=constrained(order,dm,d,rng)
                if a is None:c['closure_rejected']+=1;continue
                assert admissible(d,dm,order,a);c['admitted']+=1;st,ev,m,o=build(order,a);res=solve(st,ev,m,{v:o[s] for v,s in dm.items()},d);c[res['status']]+=1;c.update(res['stats']);row=dict(daughter=r['id'],M=M,order=order,assign=a,daughter_slots=dm,result=res);examples.setdefault(res['status'],row)
                if res['status'] not in ('contradiction_principal','contradiction_daughter','contradiction_cross'):rows.append(row)
            print('TRAP',r['id'],M,dict(c),flush=True)
    return dict(bounds=bounds,stats={k:dict(v) for k,v in stats.items()},examples=examples,rows=rows)
if __name__=='__main__':dump('g156_lineage.json',run())
