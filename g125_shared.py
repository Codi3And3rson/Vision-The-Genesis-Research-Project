"""Shared compensation: exact saturated splice constraints and native finite fan-in/out audit."""
from g124_routes import *
from g123_routing import add_provenance,compensation
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from copy import deepcopy

def saturation(st,ev):
    """If 2R=M, each annihilation has exactly two full external splices,
    each with at least one directed incoming wire. This implies saturation;
    on exact periods conservation forces R=M/2."""
    out=[]
    for t,(p,birth) in enumerate(ev):
        if birth:continue
        a,b=p;ag=st[t];outside=[x for x in ports(ag) if x[0] not in p]
        def opts(x,direct=False):return OR([edge(t,x,y) for y in outside if not direct or sign(ag[x[0]],x[1])!=sign(ag[y[0]],y[1])])
        for i,j in ((1,2),(2,1)) if ag[a]=='gamma' else ((1,1),(2,2)):
            x,y=(a,i),(b,j)
            for q in (opts(x),opts(y),OR([opts(x,True),opts(y,True)])):out.append('(assert '+q+')')
    return '\n'.join(out)

def check_saturation(u,p,z):
    # Equality iff each component is a full single splice with >=1 directed input.
    r=sum(c['directed_output'] for c in z['components']);loss=sum(c['directed_inputs']-c['directed_output'] for c in z['components'])
    structural=len(z['components'])==2 and all(c['splices']==1 and len(c['ends'])==2 and c['directed_inputs']>=1 for c in z['components'])
    assert (loss==4-2*r)==structural,(u.state(),p,z,loss,r)
    return structural,r,loss

def local():
    from g064_recurrence import matchings
    c=Counter();h=Counter()
    for kind in ('gamma','delta'):
        for n in (2,3,4):
            for tail in product(('gamma','delta'),repeat=n-2):
                ps=[(a,i) for a in range(1,n+1) for i in range(3) if (a,i) not in ((1,0),(2,0))]
                for ws in matchings(ps,n<4):
                    u=Universe(capacity=32,fuel=32)
                    for k in (kind,kind)+tail:u.new_agent(k)
                    u.connect((1,0),(2,0))
                    for x,y in ws:u.connect(x,y)
                    v,z=transition(u,(1,2));sat,r,loss=check_saturation(u,(1,2),z);c['cases']+=1;c['saturated']+=sat;h[sat,r,loss]+=1
    return dict(stats=dict(c),hist=[[int(s),r,l,n] for (s,r,l),n in sorted(h.items())])

def query_minimal(row):
    spec=row['spec'];st,ev,m=build(spec);T=len(ev);assert T==4
    s,names=encode(st,ev,m,False);s+='\n'+saturation(st,ev)
    solver=Solver();status,model=solver.run(s,names,timeout=3000);out={**row,'saturated':status,'population':[len(x) for x in st]}
    if status=='sat':
        u,tr,c=materialize(st,ev,m,model);z=analyse(c['initial'],tr,m);assert z['stats']['directed_ann_outputs']==1;out['witness']=c;out['routes']=z['stats']
    if status!='unsat':
        base=s+'\n'+add_provenance(st,ev,m);pos=[i for i,k in enumerate(spec['order']) if k=='M'];neg=[i for i,k in enumerate(spec['order']) if k!='M'];a,b=pos
        coupled=OR([f'h0_{a}_{b}',f'h0_{b}_{a}'])
        # A necessary direct return into the unique mixed source; ask for any return first.
        ret=OR([f'h0_{i}_{j}' for i in neg for j in pos]);q=base+'\n(assert '+AND(coupled,ret)+')'
        out['shared'],_=solver.run(q,names,timeout=3000)
        if out['shared']!='unsat':
            q=s+'\n'+compensation(st,ev,m,spec['order'],'balanced')
            out['balanced'],model=solver.run(q,names,timeout=3000)
            if out['balanced']=='sat':
                u,tr,c=materialize(st,ev,m,model);out['balanced_witness']=c
    return out

def specs():
    for i,r in enumerate(read('g121_slots.json')['rows']):
        yield dict(group='base',index=i,spec={k:r[k] for k in ('order','g','d')}|dict(delays=[],scaffold=[]))
    # all one-extra slots for the 40 base templates known to admit unrestricted recurrence
    for i,r in enumerate(read('g121_slots.json')['rows']):
        if r['unrestricted']!='sat':continue
        for sp,k in product(('g','d'),range(4)):
            yield dict(group='delayed_positive_base',index=i,spec={x:r[x] for x in ('order','g','d')}|dict(delays=[[sp,k,1]],scaffold=[]))

def search():
    stats=Counter();rows=[]
    with ProcessPoolExecutor(max_workers=4) as p:
        for r in p.map(query_minimal,specs(),chunksize=2):
            rows.append(r);stats[r['group']]+=1;stats['saturated_'+r['saturated']]+=1
            for k in ('shared','balanced'):
                if k in r:stats[k+'_'+r[k]]+=1
            if len(rows)%100==0:print(len(rows),dict(stats),flush=True)
    return dict(stats=dict(stats),rows=rows)

def finite():
    """A single mixed principal may carry several annihilation phase labels.
    Search the actual finite traces for shared ancestors and multiple descendants.
    Track direct causal edges separately from transitive ancestry."""
    groups={'g118':read('g118_survey.json')['rows'],'g120':read('g120_native.json')['rows']};stats=Counter();examples={};rows=[]
    for group,rs in groups.items():
        for i,r in enumerate(rs):
            u=clone(r['initial']);v=clone(u);tr=r['path']['trace'];c=Raw(u);kinds=[];clean=[];good=not passive(u)[0] and not mixed_cycle(u)
            for p in tr:
                kinds.append('M' if c.u.agents[p[0]]!=c.u.agents[p[1]] else 'A');c.step(tuple(p));good=good and not passive(c.u)[0] and not mixed_cycle(c.u);clean.append(good)
            g=nx.DiGraph();g.add_nodes_from(range(len(tr)));g.add_edges_from((a,b) for b,ps in enumerate(c.parents) for a in ps)
            pos={j for j,k in enumerate(kinds) if k=='M'};neg=set(g)-pos;stats['roots']+=1;stats['events']+=len(tr)
            direct={j:set(g.predecessors(j))&neg for j in pos};shared=[j for j in sorted(pos) if len(direct[j])>=2];clean_shared=[j for j in shared if clean[j]]
            # A single event's causal support can propagate to multiple creation events via mixed-only paths.
            mg=g.subgraph(pos);coupled=[]
            for j in pos:
                if direct[j]:
                    ds=nx.descendants(mg,j)
                    if ds:coupled.append((j,sorted(ds)))
            clean_coupled=[(j,ds) for j,ds in coupled if any(clean[k] for k in ds)]
            stats['roots_shared']+=bool(shared);stats['roots_clean_shared']+=bool(clean_shared);stats['shared_mixed_events']+=len(shared);stats['clean_shared_events']+=len(clean_shared);stats['roots_coupled']+=bool(coupled);stats['roots_clean_coupled']+=bool(clean_coupled);stats['coupled_mixed_events']+=len(coupled)
            if shared or coupled:rows.append(dict(group=group,index=i,shared=shared,clean_shared=clean_shared,coupled=coupled,clean_coupled=clean_coupled))
            for key,js in [('shared',clean_shared),('coupled',[j for j,ds in clean_coupled]),('both',[j for j,ds in clean_coupled if j in clean_shared])]:
                if js:
                    j=min(js);end=j if key=='shared' else min(k for a,ds in clean_coupled if a==j for k in ds if clean[k]);length=end+1
                    if key not in examples or (len(u.agents),length)<(len(examples[key]['initial']['agents']),len(examples[key]['trace'])):
                        z=analyse(u.state(),tr[:length]);examples[key]=dict(initial=u.state(),trace=tr[:length],kinds=kinds[:length],parents=[sorted(x) for x in c.parents[:length]],target=j,end=end,group=group,index=i,stats=z['stats'])
    return dict(stats=dict(stats),rows=rows,examples=examples)

if __name__=='__main__':
    import sys
    job=sys.argv[1];r=globals()[job]();write('g125_'+job+'.json',r);print(r['stats'],flush=True)
