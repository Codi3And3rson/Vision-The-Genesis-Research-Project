"""G088: isolated preparation boundary, exact inverse search and forward audit."""
from collections import Counter
from itertools import combinations
import random,json
from pathlib import Path
from genesis_kernel import Universe
from g082_inverse import edges,build,key,inverse_ann,inverse_comm
from g084_later import loop
from g086_cleanup import world
ROOT=Path(__file__).parent
FIX=(1,2,3) # core dock aux1, collector dock aux1, active receiver principal

def target():
    return build({1:'delta',2:'delta',3:'gamma',4:'delta',5:'gamma',6:'gamma'},[((1,1),(4,0)),((2,1),(5,0)),((3,0),(6,0)),*(( (a,1),(a,2)) for a in (4,5,6))])

def local_baseline():
    u,m=world(1);s=m['stages'][0];keep=[1,2,*[s[k] for k in ('t','h','c','v','f','k','j','x')]]
    mp={1:4,2:5,s['x']:3};mp.update({a:i+6 for i,a in enumerate(a for a in keep if a not in mp)})
    es=[( (mp[a[0]],a[1]),(mp[b[0]],b[1])) for a,b in edges(u) if a[0] in keep and b[0] in keep]
    es.extend([((mp[s['h']],1),(1,1)),((mp[s['k']],2),(2,1))]);return build({1:'delta',2:'delta',**{mp[a]:u.agents[a] for a in keep}},es)

def initial_roles(u):
    ps=u.active_pairs()
    if len(ps)!=1 or set(ps[0])&set(FIX):return None
    a,b=ps[0]
    if u.agents[a]=='gamma':a,b=b,a
    if not loop(u,a,'delta') or u.agents[b]!='gamma':return None
    cols=[c for c in u.agents if c not in FIX and c not in (a,b) and loop(u,c,'gamma')]
    return (a,cols[0],b) if len(cols)==1 else None

def audit(u,limit=800,stop=False,literal=False):
    r=initial_roles(u);assert r;orig,col,trig=r;floor=u.next_id;memo={};states=0;examples={}
    def visit(v,anc,first,cb,path):
        nonlocal states
        k=(tuple(sorted(v.agents.items())),edges(v),v.next_id,v.fuel,tuple(sorted(anc.items())),first,cb)
        if not literal and k in memo:return memo[k]
        if states>=limit:return Counter(node_bound=1)
        states+=1;ps=v.active_pairs();hit=next((p for p in ps if 3 in p),None);reason=None
        def dock(d,kind,mask):
            p=v.wires.get((d,1));return p[0] if p and p[1]==0 and p[0]>=floor and loop(v,p[0],kind) and anc.get(p[0],0)&mask else None
        if any(set(p)&{1,2} for p in ps):label='unsafe';reason='dock_active'
        elif hit:
            a=next(x for x in hit if x!=3);d=dock(1,'delta',1);g=dock(2,'gamma',2)
            good=d is not None and g is not None and a>=floor and loop(v,a,'gamma') and anc.get(a,0)&2 and first and not set(first)&v.agents.keys() and d not in first and cb and (a not in cb or g not in cb) and {orig,col}.isdisjoint(v.agents) and len({d,g,a})==3 and set(v.agents)=={*FIX,d,g,a} and ps==[hit]
            label='strict' if good else 'unsafe';reason=None if good else 'receiver_before_ready_or_lineage'
        elif not ps:label='terminal_reject'
        elif not v.fuel:label='fuel_bound'
        else:
            label=None;out=Counter()
            for p in ps:
                mixed={v.agents[a] for a in p}=={'gamma','delta'}
                if mixed and len(v.agents)+2>v.capacity:out['capacity_bound']+=1;continue
                w=Universe.from_state(v.state());aa=dict(anc);mask=0
                for a in p:mask|=aa.pop(a,0)
                ff=(v.next_id,v.next_id+1) if orig in p and mixed else first
                cc=(v.next_id+2,v.next_id+3) if col in p and mixed else cb
                w.rewrite(*p)
                for a in set(w.agents)-set(v.agents):aa[a]=mask
                out.update(visit(w,aa,ff,cc,path+[p]))
                if stop and (out['unsafe'] or out['terminal_reject']):break
        if label:
            out=Counter({label:1});examples.setdefault(label,dict(pairs=path,state=v.state(),reason=reason,first=first,collector_birth=cb,ancestry=anc))
        if not literal:memo[k]=out
        return out
    c=visit(u,{orig:1,col:2},(),(),[]);return dict(counts=dict(c),states=states,examples=examples,initial=u.state(),roles=r)

def inverse_search(beam=12,seed=8801,maxcomm=4):
    rng=random.Random(seed);t=target();front=[(t,0,0)];stats=Counter();rows=[];seen=set()
    for depth in range(1,2*maxcomm+3):
        new={}
        for u,A,C in front:
            def add(v,a,c,p):
                if any(set(q)&set(FIX) for q in v.active_pairs()):return
                k=key(v,FIX)
                if k is None:return
                kk=(k,a,c)
                if kk in new:return
                w=Universe.from_state(v.state());w.rewrite(*p);assert key(w,FIX)==key(u,FIX)
                stats['roundtrips']+=1;new[kk]=(v,a,c)
                if len(v.agents)==10 and a==c+2 and c>=2 and initial_roles(v) and k not in seen:
                    seen.add(k);v.capacity=32;v.fuel=24;z=audit(v,limit=1200,stop=False);rows.append(z)
            if C<maxcomm:
                for v,p in inverse_comm(u,FIX):add(v,A,C+1,p)
            if A<maxcomm+2 and len(u.agents)<16:
                for x,y in combinations(edges(u),2):
                    for v,p in inverse_ann(u,x,y):add(v,A+1,C,p)
        vals=list(new.values());rng.shuffle(vals)
        # Prefer removal of final native agents, exact commutation patterns and plausible population.
        vals.sort(key=lambda z:(sum(a in z[0].agents for a in (4,5,6)),not any(inverse_comm(z[0],FIX)),abs(len(z[0].agents)-10),len(z[0].active_pairs())))
        front=vals[:beam];stats[f'layer_{depth}_generated']=len(vals);stats[f'layer_{depth}_retained']=len(front)
        print(depth,len(vals),len(rows),flush=True)
        if not front:break
    return dict(stats=dict(stats),rows=rows,beam=beam,seed=seed,maxcomm=maxcomm)

if __name__=='__main__':
    a=audit(local_baseline());print('baseline',a['counts'],a['states'],flush=True)
    r=inverse_search();(ROOT/'g088_inverse.json').write_text(json.dumps(r,separators=(',',':'))+'\n');print(r['stats'],flush=True)

def local_candidates():
    from itertools import product
    from g064_recurrence import matchings
    u=local_baseline();orig,col,trig=initial_roles(u);helpers=set(u.agents)-set(FIX)-{orig,col,trig};seen=set()
    for dead in combinations(sorted(helpers),2):
        kept=[e for e in edges(u) if not {a[0] for a in e}&set(dead)]
        ports=sorted(a for e in edges(u) for a,b in (e,e[::-1]) if a[0] not in dead and b[0] in dead)
        remain=sorted(helpers-set(dead))
        for join in matchings(ports,False):
            es=kept+list(join)
            for symbols in product(('gamma','delta'),repeat=len(remain)):
                kinds={a:k for a,k in u.agents.items() if a not in dead};kinds.update(zip(remain,symbols));v=build(kinds,es)
                r=initial_roles(v)
                if not r or r!=(orig,col,trig):continue
                # Connected via all agents, excluding auxiliary self loops.
                seen_ids={orig}
                while True:
                    n=len(seen_ids)
                    for a,b in es:
                        if a[0] in seen_ids or b[0] in seen_ids:seen_ids.update((a[0],b[0]))
                    if n==len(seen_ids):break
                if seen_ids!=set(kinds):continue
                k=key(v,FIX)
                if k in seen:continue
                seen.add(k);v.capacity=32;v.fuel=24;yield v

def sample_candidates(n=4000,seed=8802):
    rng=random.Random(seed);seen=set();attempts=0
    while len(seen)<n and attempts<n*100:
        attempts+=1;kinds={1:'delta',2:'delta',3:'gamma',4:'delta',5:'gamma',6:'gamma',**{i:rng.choice(('gamma','delta')) for i in range(7,11)}}
        es=[((4,1),(4,2)),((5,1),(5,2)),((4,0),(6,0))]
        ports=[(1,1),(2,1),(3,0),(5,0),(6,1),(6,2)]+[(i,j) for i in range(7,11) for j in range(3)]
        rng.shuffle(ports);es+=list(zip(ports[::2],ports[1::2]));v=build(kinds,es)
        if initial_roles(v)!=(4,5,6):continue
        ids={4}
        while True:
            old=len(ids)
            for a,b in es:
                if a[0] in ids or b[0] in ids:ids.update((a[0],b[0]))
            if len(ids)==old:break
        if ids!=set(kinds):continue
        k=key(v,FIX)
        if k in seen:continue
        seen.add(k);v.capacity=32;v.fuel=24;yield v

def forward_run(candidates,limit=200):
    rows=[];tot=Counter()
    for v in candidates:
        z=audit(v,limit=limit,stop=True);c=z['counts'];status='rejected' if c.get('unsafe') or c.get('terminal_reject') else 'inconclusive' if any('bound' in x for x in c) else 'strict'
        tot[status]+=1;tot['states']+=z['states'];tot.update(c);rows.append(dict(initial=z['initial'],counts=c,status=status,states=z['states'],examples=z['examples']))
    return dict(summary=dict(tot),rows=rows,limit=limit)
