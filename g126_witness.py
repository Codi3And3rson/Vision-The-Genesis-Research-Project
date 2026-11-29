"""Native certification of the first positive periodic return in this catalogue."""
from g126_propagation import *
from g119_period import instantiate,Run,ready,maximum_ideal,all_ideals

def certify(c,periods=256,pump=64):
    u=clone(c['initial']);m={int(a):b for a,b in c['mapping'].items()};t=fixed_transducer(u,c['trace'],m);g=phase_graph(t);p={i for i,w in enumerate(t['weights']) if w>0};z=gateway(g,p,set(g)-p);gain,ideal=maximum_ideal(g,t['weights']);assert gain==all_ideals(g,t['weights'])[-1][0]==z['gain'];assert connected(u)
    h,stats,lineage=verify(c);prop=propagation(lineage['spec']);assert z['descendants']==prop['reachable'];assert z['gain']>=prop['gain_lower_bound'];a=analyse(c['initial'],c['trace'],m);assert len(a['directed_to_mixed'])==1
    v=clone(u);local=[]
    for i,pair in enumerate(c['trace']):
        w,d=transition(v,pair)
        if d['rule']!='gamma-delta':
            R=sum(x['directed_output'] for x in d['components']);L=sum(x['directed_inputs']-x['directed_output'] for x in d['components']);local.append(dict(phase=i,R=R,L=L,slack=4-2*R-L,components=d['components']))
        v=w
    assert sum(x['slack'] for x in local)==2
    raw,tok,run,expected=instantiate(u,c['trace'],t,pump);v=Run(u,tok);done=set();pops=[len(u.agents)]
    for e in range(len(expected)):
        if e%len(c['trace']) not in ideal:continue
        assert set(expected[e])<=done and ready(v,run.events[e]);v.execute(run.events[e]);done.add(e);pops.append(len(v.u.agents))
    assert pops[-1]==len(u.agents)+gain*pump
    return dict(witness=c,phase_edges=[[a,b,d['lag']] for a,b,d in sorted(g.edges(data=True))],gateway=z,handshake=h,propagation=prop,annihilation_components=local,return_routes=a['ann_to_mixed'],directed_returns=a['directed_to_mixed'],native_replay=repeat_fixed(c,periods),pump=dict(periods=pump,phases=ideal,rewrites=len(done),gain=gain,population=pops,terminal=v.u.state()))

def experiment():
    rows=[];stats=Counter()
    for f in ('g126_target.json','g126_full.json'):
        for r in read(f)['rows']:
            if r['budget']!='sat':continue
            c=r['witness'];z=certify(c);st,ev,m=build(r['spec']);s,names=encode(st,ev,m,False);s+='\n'+budget(st,ev,1);solver=Solver();models=[];term=None
            # Exhaustively block each exact initial wire matching in this positive lifetime class.
            for _ in range(64):
                status,model=solver.run(s,names,timeout=5000)
                if status!='sat':term=status;break
                u,tr,w=materialize(st,ev,m,model);h,a,l=verify(w);assert h['requires_return']==[3];models.append(dict(initial=w['initial'],gain=a['gain'],connected=connected(u),canon=repr(canon(u))))
                s+='\n(assert '+OR([f'(not {x})' if x in model else x for x in names])+')'
            stats['positive_templates']+=1;stats['models']+=len(models);stats['enumeration_'+str(term)]+=1;stats['native_periods']+=z['native_replay']['periods'];stats['native_rewrites']+=z['native_replay']['rewrites'];stats['pump_steps']+=z['pump']['rewrites'];rows.append(dict(spec=r['spec'],certificate=z,models=models,model_enumeration=term))
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    r=experiment();write('g126_witness.json',r);print(r['stats'],flush=True)
