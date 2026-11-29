"""Native two-return controls by composition and single cross-component rewiring."""
from g127_search import *
from g127_cover import compressed
from g119_period import instantiate,Run,ready

def certify(c,periods=32):
    u=clone(c['initial']);m={int(a):b for a,b in c['mapping'].items()};t=fixed_transducer(u,c['trace'],m);g=phase_graph(t);p={i for i,w in enumerate(t['weights']) if w>0};z=compressed(g,p,set(g)-p);gain,ideal=maximum_ideal(g,t['weights']);assert gain==z['gain'];h,a,_=verify(c);assert sorted(z['entries'])==h['requires_return'];raw,tok,run,expected=instantiate(u,c['trace'],t,periods);v=Run(u,tok);done=set()
    for e in range(len(expected)):
        if e%len(c['trace']) in ideal:
            assert set(expected[e])<=done and ready(v,run.events[e]);v.execute(run.events[e]);done.add(e)
    assert len(v.u.agents)==len(u.agents)+gain*periods
    return dict(routes=a,cover=z,phase_edges=[[x,y,d['lag']] for x,y,d in g.edges(data=True)],replay=repeat_fixed(c,64),pump=dict(periods=periods,rewrites=len(done),gain=gain,population=len(v.u.agents)))

def experiment():
    c=read('g126_witness.json')['rows'][0]['certificate']['witness'];base=combine(c,c,[0,1]*8);u=clone(base['initial']);assert not connected(u);control=certify(base);assert control['routes']['directed_ann_outputs']==2 and len(control['cover']['entries'])==2
    cc=nx.Graph();cc.add_nodes_from(u.agents);cc.add_edges_from((a[0],b[0]) for a,b in edges(u));comps=list(nx.connected_components(cc));assert len(comps)==2;ws=[[e for e in sorted(edges(u)) if e[0][0] in a] for a in comps];stats=Counter();hist=Counter();examples=[];seen=set();m={int(a):b for a,b in base['mapping'].items()}
    for (a,b),(x,y) in product(*ws):
        for p,q in ((x,y),(y,x)):
            stats['cross_switches']+=1;v=clone(u)
            for k in (a,b,x,y):del v.wires[k]
            v.connect(a,p);v.connect(b,q);v.validate()
            if not connected(v):stats['disconnected']+=1;continue
            initial=v.state();start=set(v.active_pairs());used=set();clean=not passive(v)[0]
            for step in base['trace']:
                step=tuple(sorted(step))
                if step not in v.active_pairs():stats['blocked_trace']+=1;break
                v.rewrite(*step);used.add(step);clean=clean and not passive(v)[0]
            else:
                stats['legal_trace']+=1
                if not verify_mapping(clone(initial),v,m):stats['boundary_mismatch']+=1;continue
                stats['exact_return']+=1
                if not clean or not start<=used:stats['not_clean_or_fair']+=1;continue
                stats['fair_clean_return']+=1;key=canon(clone(initial))
                if key in seen:continue
                seen.add(key);w=dict(initial=initial,trace=base['trace'],mapping=m);z=certify(w);hist[len(z['cover']['entries']),z['routes']['directed_ann_outputs'],z['cover']['gain']]+=1;examples.append(dict(witness=w,certificate=z))
    return dict(stats=dict(stats),hist=[[*k,v] for k,v in sorted(hist.items())],control=dict(witness=base,certificate=control),connected=examples)
if __name__=='__main__':
    r=experiment();write('g127_couple.json',r);print(r['stats'],r['hist'],flush=True)
