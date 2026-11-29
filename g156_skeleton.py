"""Productive lifetime skeletons. Partial-wire fixed point is a sound rejection
filter: unknown initial wires are never treated as known free ports.
A successful complete fixed point must independently execute natively.
"""
import collections,itertools,json,random
from pathlib import Path
from genesis_kernel import Universe
from g143_guard import clone,components,wires
from g151_turnover import sub
from g064_recurrence import verify_mapping

def load(n):return json.loads(Path(n).read_text())
def dump(n,v):Path(n).write_text(json.dumps(v,indent=2)+'\n')
def pair(a,b):return tuple(sorted((a,b)))
def typ(slot):return 'delta' if slot[1]<2 else 'gamma'
def born_edges(ids):
    p,q,r,s=ids
    return [((p,1),(r,1)),((p,2),(s,1)),((q,1),(r,2)),((q,2),(s,2))]

def daughter_groups(d):
    # All nonempty injections of actual daughter agents into a single birth quartet.
    # Mandatory co-surviving cross-species auxiliary edges must agree exactly.
    by=collections.defaultdict(list)
    for a,s in d.agents.items():by[s].append(a)
    out=[]
    for n in range(1,5):
        for inds in itertools.combinations(range(4),n):
            sets=[by[typ((0,i))] for i in inds]
            for vals in itertools.product(*sets):
                if len(set(vals))<n:continue
                m=dict(zip(inds,vals));ok=True
                for i,j in itertools.product((0,1),(2,3)):
                    if i in m and j in m and d.wires.get((m[i],j-1))!=(m[j],i+1):ok=False;break
                if ok:out.append(m)
    return out

def exact_partition(d,groups):
    ids=sorted(d.agents);bit={a:1<<i for i,a in enumerate(ids)};options=collections.defaultdict(set)
    for g in groups:
        k=sum(bit[a] for a in g.values())
        for a in g.values():options[bit[a]].add(k)
    memo={0:0};choice={}
    def opt(k):
        if k in memo:return memo[k]
        b=k&-k;z=min((1+opt(k^s),s) for s in options[b] if s&k==s);memo[k]=z[0];choice[k]=z[1];return z[0]
    k=(1<<len(ids))-1;m=opt(k);part=[]
    while k:
        s=choice[k];part.append(next(g for g in groups if sum(bit[a] for a in g.values())==s));k^=s
    return m,part,len(memo)

def partition_random(d,groups,rng,M):
    remaining=set(d.agents);part=[]
    # Assign all daughter agents to birth quartets before selecting other lineages.
    while remaining:
        a=min(remaining);c=[g for g in groups if a in g.values() and set(g.values())<=remaining]
        if len(part)+len(remaining)>M:
            k=max(map(len,c));c=[g for g in c if len(g)==k]
        g=rng.choice(c);part.append(g);remaining-=set(g.values())
    if len(part)>M:return None
    rng.shuffle(part);return part

def build(order,assign,delays=None):
    """assign[species] lists birth slot (event index, birth index) for each
    consumption incidence; remaining slots are daughter emissions. FIFO wrap."""
    delays=delays or {};born={};consume=collections.defaultdict(list);births={}
    for i,k in enumerate(order):
        if k=='M':births[i]=[(i,j) for j in range(4)];born.update({s:i for s in births[i]})
    for sp in ('gamma','delta'):
        slots=[i for i,k in enumerate(order) for _ in range(1 if k=='M' else 2 if k==sp[0].upper() else 0)]
        assert len(slots)==len(assign[sp]);assert len(set(assign[sp]))==len(slots)
        for i,s in zip(slots,assign[sp]):assert typ(s)==sp;consume[i].append(s)
    dead={s:i for i,ss in consume.items() for s in ss};queue={s:[] for s in born};n=1
    for s in sorted(dead):
        for _ in range(int(dead[s]<=born[s])+delays.get(s,0)):queue[s].append(n);n+=1
    initial={s:list(v) for s,v in queue.items()};stages=[{a:typ(s) for s,v in queue.items() for a in v}];ev=[]
    for i,k in enumerate(order):
        p=tuple(queue[s].pop(0) for s in consume[i]);ids=[]
        for s in births.get(i,[]):queue[s].append(n);ids.append(n);n+=1
        ev.append((p,ids));stages.append({a:typ(s) for s,v in queue.items() for a in v})
    mapping={a:b for s in dead for a,b in zip(initial[s],queue[s])};assert len(mapping)==len(stages[0]);assert all(len(initial[s])==len(queue[s]) for s in dead)
    outgoing={s:queue[s][0] for s in born if s not in dead};assert len(stages[-1])==len(mapping)+len(outgoing)
    return stages,ev,mapping,outgoing

def transfer(w,st,p,ids):
    """Partial relation only. All missing wires are unknown. Independent path
    contraction through known edges plus native boundary equations."""
    a,b=p;sa=st[a];sb=st[b];dead=set(p);out={};adj=collections.defaultdict(list)
    if ids:
        if sa=='delta':a,b=b,a
        x,y,z,t=ids
        links=[((a,1),(x,0)),((a,2),(y,0)),((b,1),(z,0)),((b,2),(t,0))]+born_edges(ids)
    else:
        links=[((a,i),(b,3-i if sa=='gamma' else i)) for i in (1,2)]
    for x,y in list((x,y) for x,y in w.items() if x<y and not (x[0] in dead and x[1]==0 or y[0] in dead and y[1]==0))+links:
        adj[x].append(y);adj[y].append(x)
    seen=set()
    for x in adj:
        if x in seen:continue
        q=[x];seen.add(x);external=[]
        while q:
            z=q.pop()
            if z[0] not in dead:external.append(z)
            for y in adj[z]:
                if y not in seen:seen.add(y);q.append(y)
        assert len(external)<=2
        if len(external)==2:
            x,y=external;out[x]=y;out[y]=x
    return out

def pull(w,m):
    inv={v:k for k,v in m.items()};return {(inv[a],i):(inv[b],j) for (a,i),(b,j) in w.items() if a in inv and b in inv}

def solve(stages,ev,m,outmap,d,limit=64,pin=None):
    # Least fixed point of monotone partial matching. Wrong known wires exclude
    # every completion of this skeleton, not just a particular initial graph.
    w={} if pin is None else dict(pin.wires);stats=collections.Counter();seen=[]
    D=set(outmap.values());P=set(m.values());assert not D&P
    final_d=None if d is None else {(outmap[a],i):(outmap[b],j) for (a,i),(b,j) in d.wires.items()}
    for it in range(limit):
        init=dict(w);stats['iterations']+=1
        for t,((a,b),ids) in enumerate(ev):
            for x,y in [((a,0),(b,0)),((b,0),(a,0))]:
                if x in w and w[x]!=y:return dict(status='contradiction_principal',iteration=it,event=t,stats=dict(stats))
            w=transfer(w,stages[t],(a,b),ids);stats['strand_steps']+=1
        for x,y in w.items():
            if final_d is not None and x[0] in D and final_d.get(x)!=y:return dict(status='contradiction_daughter',iteration=it,stats=dict(stats))
            if x[0] in P and y[0] in D:return dict(status='contradiction_cross',iteration=it,stats=dict(stats))
        w=pull(w,m)
        if pin is not None and w!=init:return dict(status='contradiction_pinned',iteration=it,stats=dict(stats))
        assert all(w.get(x)==y for x,y in init.items()),'nonmonotone fixed-point iteration'
        if w==init:
            complete=len(w)==3*len(stages[0]);stats['known_parent_ports']=len(w)
            if not complete:return dict(status='partial_fixed_point',stats=dict(stats),known=[list(x) for x in w.items() if x[0]<x[1]])
            u=Universe(capacity=8192,fuel=1000000,agents=stages[0].copy(),next_id=max(stages[0],default=0)+1,wires=w.copy());u.validate();v=clone(u);trace=[]
            for t,(p,ids) in enumerate(ev):
                if pair(*p) not in v.active_pairs():return dict(status='contradiction_unenabled',event=t,stats=dict(stats))
                n=v.next_id;v.rewrite(*p);assert list(range(n,v.next_id))==ids;trace.append(p)
            # Only native replay can establish a positive result.
            if final_d is not None and any(v.wires.get(x)!=y for x,y in final_d.items()):return dict(status='contradiction_final_daughter',stats=dict(stats))
            assert not any(a in D and b in P for (a,i),(b,j) in v.wires.items());parent=sub(v,P);assert verify_mapping(u,parent,m)
            return dict(status='native_witness' if len(components(u))==1 else 'disconnected_witness',stats=dict(stats),initial=u.state(),trace=trace,final=v.state(),mapping=m,daughter_mapping=outmap)
        seen.append(len(w))
    return dict(status='iteration_limit',stats=dict(stats))

def sample(d,groups,M,order,rng):
    part=partition_random(d,groups,rng,M)
    if part is None:return None
    bp=[i for i,k in enumerate(order) if k=='M'];selected=rng.sample(bp,len(part));dm={a:(t,j) for t,g in zip(selected,part) for j,a in g.items()};assign={}
    for sp in ('gamma','delta'):
        slots=[(i,j) for i in bp for j in range(4) if typ((i,j))==sp and (i,j) not in dm.values()];rng.shuffle(slots);assign[sp]=slots
    st,ev,m,o=build(order,assign);assert set(dm.values())==set(o);return st,ev,m,{a:o[s] for a,s in dm.items()},dict(order=order,assign=assign,daughter_slots=dm)

def experiment():
    rng=random.Random(156001);rows=[];counts=collections.Counter();partitions=[];examples={}
    for r in load('g136_cores.json')['rows']:
        d=clone(r['min_state']);gs=daughter_groups(d);mn,part,states=exact_partition(d,gs);c=collections.Counter(len(g) for g in gs);partitions.append(dict(id=r['id'],groups=dict(c),minimum_births=mn,partition=part,dp_states=states))
        print('PART',r['id'],mn,c,states,flush=True)
        pop=collections.Counter(d.agents.values());g=pop['gamma'];dd=pop['delta']
        for M in (max(g,dd),max(g,dd)+2,max(g,dd)+4,max(g,dd)+6):
            A=(M-g)//2;B=(M-dd)//2
            for j in range(300):
                order=list('M'*M+'G'*A+'D'*B)
                if j%3==1:rng.shuffle(order)
                elif j%3==2:order=list('G'*A+'D'*B+'M'*M);rng.shuffle(order[:0]) # separate ann-first ordering
                s=sample(d,gs,M,order,rng)
                if s is None:counts['partition_failed']+=1;continue
                st,ev,m,dm,spec=s;z=solve(st,ev,m,dm,d);key=z['status'];counts[key]+=1;counts['strand_steps']+=z['stats'].get('strand_steps',0);counts['iterations']+=z['stats'].get('iterations',0)
                row=dict(parent=r['id'],M=M,A=A,B=B,initial_population=len(st[0]),spec=spec,result=z);rows.append(row);examples.setdefault(key,row)
            print('SEARCH',r['id'],M,dict(counts),flush=True)
    dump('g156_skeleton.json',dict(counts=dict(counts),partitions=partitions,rows=rows,examples=examples))
if __name__=='__main__':experiment()
