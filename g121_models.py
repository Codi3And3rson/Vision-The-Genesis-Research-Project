"""Enumerate initial wire assignments, not rank-variable models, for feasible base templates."""
from g121_extended import *

def models(solver,script,names,limit=256):
    z=solver.z;cfg=z.Z3_mk_config();ctx=z.Z3_mk_context(cfg);z.Z3_del_config(cfg);out=[]
    def eval(s):return z.Z3_eval_smtlib2_string(ctx,s.encode()).decode().strip()
    try:
        msg=eval('(set-option :timeout 3000)\n'+script);assert not msg,msg
        for i in range(limit+1):
            s=eval('(check-sat)');assert s in ('sat','unsat','unknown'),s
            if s!='sat':return s,out
            if i==limit:return 'model_budget',out
            vals=dict(re.findall(r'\((e\w+) (true|false)\)',eval('(get-value ('+' '.join(names)+'))')));assert set(vals)==set(names)
            model={k for k,v in vals.items() if v=='true'};out.append(model)
            assert not eval('(assert '+OR([f'(not {x})' if x in model else x for x in names])+')')
    finally:z.Z3_del_context(ctx)

def experiment():
    s=Solver();base=read('g121_slots.json')['rows'];rows=[];distinct={};stats=Counter()
    for i,r in enumerate(base):
        if r['unrestricted']!='sat':continue
        st,ev,m=template(tuple(r['order']),r['g'],r['d']);status,ms=models(s,*encode(st,ev,m,False));stats['templates']+=1;stats[status]+=1;stats['assignments']+=len(ms);w=[]
        for model in ms:
            u,trace,cert=materialize(st,ev,m,model);stats['native_rewrites']+=len(trace);key=canon(u);assert mixed_cycle(u);stats['initial_mixed_cycle']+=1
            if key not in distinct:
                t=transducer(u,trace);z=exact(phase_graph(t),t['weights']);assert z['status']=='unbounded';cert['compensation']=z;cert['replay']=repeat_fixed(cert,32);distinct[key]=len(distinct);w.append(cert);stats['distinct']+=1;stats['distinct_population_'+str(len(u.agents))]+=1;stats['replayed_periods']+=cert['replay']['periods'];stats['replay_rewrites']+=cert['replay']['rewrites'];stats['growth_rewrites']+=cert['replay']['growth_steps']
        rows.append(dict(index=i,status=status,assignments=len(ms),new_topologies=w))
    return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    r=experiment();write('g121_models.json',r);print(r['stats'],flush=True)
