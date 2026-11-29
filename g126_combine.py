"""Compose known native periods and search coupled lifetime boundaries."""
from g126_slack import *

def combine(a,b,order):
    us=[clone(c['initial']) for c in (a,b)];cs=[a,b];v=Universe(capacity=8192,fuel=1000000);ids=[{},{}]
    for k,u in enumerate(us):
        for x,t in sorted(u.agents.items()):ids[k][x]=v.new_agent(t)
        for x,y in edges(u):v.connect((ids[k][x[0]],x[1]),(ids[k][y[0]],y[1]))
    initial=v.state();start=deepcopy(ids);ptr=[0,0];refs=[clone(u) for u in us];trace=[]
    for k in order:
        p=cs[k]['trace'][ptr[k]];ptr[k]+=1;q=tuple(sorted(ids[k][x] for x in p));n=v.next_id;j=refs[k].next_id;v.rewrite(*q);refs[k].rewrite(*p);trace.append(list(q));ids[k].update(zip(range(j,refs[k].next_id),range(n,v.next_id)))
    m={start[k][int(x)]:ids[k][y] for k,c in enumerate(cs) for x,y in c['mapping'].items()};assert verify_mapping(clone(initial),v,m)
    return dict(initial=initial,trace=trace,mapping=m)

def connected(u):
    g=nx.Graph();g.add_nodes_from(u.agents);g.add_edges_from((a[0],b[0]) for a,b in edges(u));return nx.is_connected(g)

def conn_constraint(st):
    ag=st[0];a0=min(ag);lines=[]
    # Every nonroot vertex has a neighbor of strictly smaller rank; connected iff such ranks exist.
    for a in ag:lines.append(f'(declare-const conn_{a} Int)');lines.append(f'(assert (and (<= 0 conn_{a}) (< conn_{a} {len(ag)})))')
    lines.append(f'(assert (= conn_{a0} 0))')
    for a in ag:
        if a==a0:continue
        terms=[AND(f'(< conn_{b} conn_{a})',OR([edge(0,(a,i),(b,j)) for i,j in product(range(3),repeat=2)])) for b in ag if a!=b];lines.append('(assert '+OR(terms)+')')
    return '\n'.join(lines)

def specs2():
    a=[c for r in read('g121_models.json')['rows'] for c in r['new_topologies']];b=[r['models'][0]['witness'] for r in read('g125_models.json')['rows']];rng=random.Random(126002);seen=set()
    def emit(s,group,control=None):
        s=deepcopy(s);s['delays']=sorted(s['delays']);key=json.dumps(s,sort_keys=True)
        if key not in seen:
            seen.add(key);return dict(group=group,spec=s,control=control)
    for i in range(24):
        o=[0]*4+[1]*4;rng.shuffle(o);c=combine(a[i%len(a)],b[i%len(b)],o);assert not connected(clone(c['initial']));z=extract(c);s=z['spec'];k=emit(s,'disjoint_control',z)
        if k:yield k
        # Swap consumption slots across different original components. Also vary a single residence lag.
        for j in range(3):
            q=deepcopy(s);sp=rng.choice(['g','d']);x,y=rng.sample(range(8),2)
            if j<2:q[sp][x],q[sp][y]=q[sp][y],q[sp][x]
            else:
                ds={(a,b):c for a,b,c in q['delays']};slot=(sp,x);ds[slot]=ds.get(slot,0)+1;q['delays']=[[*x,y] for x,y in ds.items() if y]
            k=emit(q,'coupled_lifetime')
            if k:yield k

def query2(row):
    st,ev,m=build(row['spec']);s,names=encode(st,ev,m,False);s+='\n'+budget(st,ev,1);solver=Solver();out={**row,'population':[len(a) for a in st]}
    if row['control']:
        c=row['control'];u=clone(c['initial']);z=analyse(c['initial'],c['trace'],c['mapping']);assert z['stats']['directed_ann_outputs']==1;assert not connected(u)
        pin,_=encode(st,ev,m,False,pin=u);out['pinned'],_=solver.run(pin+'\n'+budget(st,ev,1),names,timeout=5000);assert out['pinned']=='sat';out['pinned_wrong_budget'],_=solver.run(pin+'\n'+budget(st,ev,0),names,timeout=5000);assert out['pinned_wrong_budget']=='unsat';out['control_routes']=z['stats'];out['control_replay']=repeat_fixed(c,16)
    s+='\n'+conn_constraint(st);status,model=solver.run(s,names,timeout=6000);out['connected_budget']=status
    if status=='sat':
        u,tr,c=materialize(st,ev,m,model);assert connected(u);a=analyse(c['initial'],tr,m);assert a['stats']['directed_ann_outputs']==1;out.update(witness=c,routes=a['stats'],replay=repeat_fixed(c,32))
    if status!='unsat':
        pr,ar,full=entry_constraints(st,ev,m,row['spec']['order']);base=s+'\n'+pr;out['return'],model=solver.run(base+'\n(assert '+ar+')',names,timeout=6000)
        if out['return']=='sat':
            u,tr,c=materialize(st,ev,m,model);a=analyse(c['initial'],tr,m);assert a['ann_to_mixed'];out['return_witness']=c;out['return_routes']=a['stats']
        if out['return']!='unsat':
            out['compensated'],model=solver.run(base+'\n(assert '+full+')',names,timeout=6000)
            if out['compensated']=='sat':
                u,tr,c=materialize(st,ev,m,model);a=analyse(c['initial'],tr,m);assert a['stats']['gain']==0;out['compensated_witness']=c;out['compensated_quotient']=quotient(u,limit=4096,bound=128)
        else:out['compensated']='implied_unsat'
    else:out['return']=out['compensated']='implied_unsat'
    return out

def experiment():
    stats=Counter();rows=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(query2,specs2(),chunksize=1):
            rows.append(r);stats[r['group']]+=1
            for k in ('pinned','pinned_wrong_budget','connected_budget','return','compensated'):
                if k in r:stats[k+'_'+r[k]]+=1
            if len(rows)%10==0:print(len(rows),dict(stats),flush=True)
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    r=experiment();write('g126_combine.json',r);print(r['stats'],flush=True)
