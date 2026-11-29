from g132_expand import *
from g120_compensation import exact
from g119_period import phase_graph,instantiate
from g127_search import fixed_transducer
from g119_causal import Run,ready

def attempt(args):
    source,order,ix=args;s=reorder(source,order);r=solve_lags(s);out=dict(index=ix,order=order,timing_status=r['status'],timing_message=r['message'])
    if 'spec' not in r:return out
    s=r['spec'];out['spec']=s;out['extra']=r['extra'];st,ev,m=build(s);base,names=encode(st,ev,m,False,closed=True);status,model=Solver().run(base,names,timeout=8000);out['native_status']=status
    if status!='sat':return out
    u,tr,c=materialize(st,ev,m,model);z=shape(s);assert z['gain']==0;assert connected(u);assert not any(c['shedding']);assert set(u.active_pairs())<=set(map(tuple,c['trace']));t=fixed_transducer(u,c['trace'],{int(a):b for a,b in c['mapping'].items()});g=phase_graph(t);assert nx.is_strongly_connected(g);assert set(g.edges)==set(map(tuple,z['edges']));bound=exact(g,t['weights']);assert bound['gain']==0
    out.update(witness=c,ledger=period(c),replay=repeat_fixed(c,64),phase_edges=[[a,b,x['lag']] for a,b,x in g.edges(data=True)],bound=bound,initial=len(u.agents),ann_checks=compare(c));return out

def experiment():
    ss=[r['spec'] for r in read('g134_solver.json')['rows'] if r['status']=='sat'];rng=random.Random(134004);jobs=[]
    for s in ss:
        orders=[s['order']];seen={tuple(orders[0])}
        while len(orders)<24:
            o=s['order'].copy();rng.shuffle(o)
            if tuple(o) not in seen:seen.add(tuple(o));orders.append(o)
        jobs.extend((s,o,i) for i,o in enumerate(orders))
    rows=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(attempt,jobs):
            rows.append(r);print(r['index'],r['timing_status'],r.get('native_status'),r.get('initial'),flush=True);write('g134_realize.json',dict(rows=rows))
if __name__=='__main__':experiment()
