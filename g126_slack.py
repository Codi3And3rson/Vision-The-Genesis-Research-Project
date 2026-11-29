"""Exact slack-budget constraints and local deficit taxonomy. Observer only."""
from g125_shared import *
from g125_gateway import gateway
from g121_extended import repeat_fixed
from g119_period import maximum_ideal

def output_terms(st,ev):
    out=[]
    for t,(p,birth) in enumerate(ev):
        if birth:continue
        for x,y in combinations(ports(st[t+1]),2):
            if sign(st[t+1][x[0]],x[1])==sign(st[t+1][y[0]],y[1]):continue
            out.append(AND(edge(t+1,x,y),f'(not {edge(t,x,y)})'))
    return out

def budget(st,ev,R):
    terms=output_terms(st,ev)
    return '\n'.join([f'(assert ((_ at-most {R}) '+ ' '.join(terms)+'))',f'(assert ((_ at-least {R}) '+' '.join(terms)+'))'])

def entry_constraints(st,ev,m,order):
    T=len(ev);pos=[i for i,k in enumerate(order) if k=='M'];neg=[i for i,k in enumerate(order) if k!='M'];pr=add_provenance(st,ev,m)
    # For R=1 all direct return edges share a target. Full reachability then suffices.
    anyret=OR([f'h0_{i}_{j}' for i in neg for j in pos])
    allret=AND(*[f'h{T}_{i}_{j}' for i in neg for j in pos])
    return pr,anyret,allret

def query(row):
    st,ev,m=build(row['spec']);s,names=encode(st,ev,m,False);s+='\n'+budget(st,ev,1);solver=Solver();status,model=solver.run(s,names,timeout=3500);out={**row,'budget':status,'population':[len(a) for a in st]}
    if status=='sat':
        u,tr,c=materialize(st,ev,m,model);a=analyse(c['initial'],tr,m);assert a['stats']['directed_ann_outputs']==1
        g=nx.DiGraph();g.add_nodes_from(range(len(ev)));g.add_edges_from(a['phase_edges']);pos={i for i,k in enumerate(row['spec']['order']) if k=='M'};z=gateway(g,pos,set(g)-pos);assert z['gain']==a['stats']['gain'];out.update(witness=c,routes=a['stats'],gateway=z,replay=repeat_fixed(c,32))
    if status!='unsat':
        pr,ar,full=entry_constraints(st,ev,m,row['spec']['order']);base=s+'\n'+pr
        out['return'],model=solver.run(base+'\n(assert '+ar+')',names,timeout=4500)
        if out['return']=='sat':
            u,tr,c=materialize(st,ev,m,model);a=analyse(c['initial'],tr,m);assert a['ann_to_mixed'];out['return_witness']=c;out['return_routes']=a['stats']
        if out['return']!='unsat':
            out['compensated'],model=solver.run(base+'\n(assert '+full+')',names,timeout=6000)
            if out['compensated']=='sat':
                u,tr,c=materialize(st,ev,m,model);a=analyse(c['initial'],tr,m);assert a['stats']['gain']==0;out['compensated_witness']=c;out['compensated_quotient']=quotient(u,limit=4096,bound=128)
        else:out['compensated']='implied_unsat'
    else:out['return']=out['compensated']='implied_unsat'
    return out

def specs():
    seen=set();rng=random.Random(126001)
    def emit(s,group):
        s=deepcopy(s);s['delays']=sorted(s['delays']);k=json.dumps(s,sort_keys=True)
        if k not in seen:seen.add(k);return dict(group=group,spec=s)
    for r in read('g123_search.json')['rows']:
        if len(r['spec']['order'])==8:
            z=emit(r['spec'],'inherited_'+r['group']);
            if z:yield z
    # Unroll saturated native witnesses; vary one delay or swap consumer slots.
    for r in read('g125_models.json')['rows']:
        c=r['models'][0]['witness'];s=extract(repeat_cert(c,2))['spec'];z=emit(s,'saturated_unroll');
        if z:yield z
        for k in range(3):
            q=deepcopy(s);sp=rng.choice(['g','d']);a,b=rng.sample(range(8),2)
            if k==0:
                q[sp][a],q[sp][b]=q[sp][b],q[sp][a]
            else:
                ds={(a,b):c for a,b,c in q['delays']};slot=(sp,a)
                if k==1 and ds:slot=rng.choice(sorted(ds));ds[slot]-=1
                else:ds[slot]=ds.get(slot,0)+1
                q['delays']=[[*x,y] for x,y in ds.items() if y]
            z=emit(q,'saturated_mutation');
            if z:yield z

def search():
    rows=[];stats=Counter()
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(query,specs(),chunksize=1):
            rows.append(r);stats[r['group']]+=1
            for k in ('budget','return','compensated'):stats[k+'_'+r[k]]+=1
            if len(rows)%10==0:print(len(rows),dict(stats),flush=True)
    return dict(stats=dict(stats),rows=rows)

def local():
    from g064_recurrence import matchings
    c=Counter();h=Counter();examples={}
    for kind in ('gamma','delta'):
        for n in (2,3,4):
            for tail in product(('gamma','delta'),repeat=n-2):
                ps=[(a,i) for a in range(1,n+1) for i in range(3) if (a,i) not in ((1,0),(2,0))]
                for ws in matchings(ps,n<4):
                    u=Universe(capacity=32,fuel=32)
                    for k in (kind,kind)+tail:u.new_agent(k)
                    u.connect((1,0),(2,0))
                    for x,y in ws:u.connect(x,y)
                    v,z=transition(u,(1,2));f=3*len(u.agents)-len(u.wires);ff=3*len(v.agents)-len(v.wires);assert ff<=f
                    c['cases']+=1;sig=0;parts=[]
                    for a in z['components']:
                        s,d,r,e=a['splices'],a['directed_inputs'],a['directed_output'],len(a['ends']);delta=2*s-d-r;sig+=delta;assert delta>=0;parts.append((s,d,r,e,delta))
                    h[tuple(sorted(parts)),f-ff]+=1
                    if ff==f and sig<=2:
                        c['period_eligible_slack_'+str(sig)]+=1
                        for p in parts:
                            if p[-1]:examples.setdefault(str(p),dict(initial=u.state(),pair=[1,2],parts=parts,slack=sig,free_loss=f-ff,terminal=v.state()))
    return dict(stats=dict(c),hist=[[list(map(list,k[0])),k[1],n] for k,n in sorted(h.items())],examples=examples)
if __name__=='__main__':
    import sys
    job=sys.argv[1];r=globals()[job]();write('g126_'+job+'.json',r);print(r['stats'],flush=True)
