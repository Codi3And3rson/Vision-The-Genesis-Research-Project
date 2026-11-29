"""Independent held-out metrics, and additional endpoint targets."""
from g175_research import *

def run():
    states,_=phase_states();D=clone(states[31]);out=[]
    for a,r in zip(load('g174_design.json')['rows'],load('g175_results.json')['rows']):
        bank=[dict(core=dict(demands=a['base_core']))]+[b['learned'] for b in r['training'] if b['learned']]
        used=set().union(*(set(demands(b['core'])) for b in bank))
        # Fixed daughter-only signature panel, distinct from the initial training bank.
        ds=signatures(D);keys=sorted((k for k in ds if k not in used),key=lambda k:(-ds[k],k))[:5]
        rows=[]
        for b in r['heldout']:
            P=clone(a['candidates'][b['index']]['root']);T,_=product(P,D);C=Constraints(P,T,4)
            d={k:ds[k] for k in keys};z=deficit(Compatibility(C),d,30,600)
            if z['status']=='exact':replay(C,P,z['witness'])
            pstat=collections.Counter();passed=C.propagate(0,0,pstat) is not None
            rows.append(dict(index=b['index'],score=z,propagated=passed))
        extra=[]
        for b in r['new']:
            P=clone(b['root']);tests=[]
            for phase,k in ((31,6),(25,4),(29,4)):
                T,_=product(P,clone(states[phase]));s=solve(P,T,k,10000);tests.append(dict(phase=phase,K=k,endpoint=s))
            extra.append(dict(parent=b['parent'],tests=tests))
        out.append(dict(label=a['label'],panel=list((k,ds[k]) for k in keys),heldout=rows,extra=extra));save('g175_evaluate.json',dict(rows=out));print(a['label'],[x['score']['status'] for x in rows],sum(x['propagated'] for x in rows),[outcome(t['endpoint']) for x in extra for t in x['tests']],flush=True)
    return out
if __name__=='__main__':run()
