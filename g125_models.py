"""Enumerate all saturated models in satisfiable templates and independently replay."""
from g125_shared import *
from g125_gateway import gateway
from g121_extended import repeat_fixed

def experiment():
    rows=[];stats=Counter();seen=set();hist=Counter()
    for f in ('g125_search.json','g125_remaining.json'):
        for r in read(f)['rows']:
            if r['saturated']!='sat':continue
            st,ev,m=build(r['spec']);s,names=encode(st,ev,m,False);s+='\n'+saturation(st,ev);solver=Solver();models=[];termination=None
            for _ in range(256):
                status,model=solver.run(s,names,timeout=4000)
                if status!='sat':termination=status;break
                u,tr,c=materialize(st,ev,m,model);z=analyse(c['initial'],tr,m);a=z['stats'];assert a['directed_ann_outputs']==1
                v=clone(u)
                for p in tr:
                    w,d=transition(v,p)
                    if d['rule']!='gamma-delta':assert check_saturation(v,p,d)[0]
                    v=w
                g=nx.DiGraph();g.add_nodes_from(range(4));g.add_edges_from(z['phase_edges']);pos={i for i,k in enumerate(r['spec']['order']) if k=='M'};neg=set(g)-pos;q=gateway(g,pos,neg);assert q['gain']==a['gain'];stats['models']+=1;hist[a['mixed_source_sccs'],a.get('ann_output_to_mixed',0),a['gain']]+=1
                k=canon(u);fresh=k not in seen;seen.add(k);stats['distinct_topologies']+=fresh
                rep=repeat_fixed(c,64);stats['periods']+=rep['periods'];stats['native_rewrites']+=rep['rewrites'];stats['growth_rewrites']+=rep['growth_steps'];stats['max_peak']=max(stats['max_peak'],rep['peak']);assert rep['growth_steps']==32
                models.append(dict(witness=c,routes=a,gateway=q,replay=rep))
                # Exclude exactly the initial wire matching, not the phase labels or other auxiliary solver vars.
                s+='\n(assert '+OR([f'(not {x})' if x in model else x for x in names])+')'
            stats['templates']+=1;stats['enumeration_'+str(termination)]+=1;rows.append(dict(index=r['index'],group=r['group'],spec=r['spec'],termination=termination,models=models))
    return dict(stats=dict(stats),hist=[list(k)+[v] for k,v in sorted(hist.items())],rows=rows)
if __name__=='__main__':
    r=experiment();write('g125_models.json',r);print(r['stats'],r['hist'])
