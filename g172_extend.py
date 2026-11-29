"""Fill the intervening integrated budgets and test all lower redesigned budgets."""
from g172_reach import *

def run():
    source=load('g172_results.json');roots={r['label']:r for r in load('g168_repair.json')['rows']};states,_=phase_states();out=dict(integrated=[],redesign=[])
    for a in source['integrated']:
        R=clone(roots[a['label']]['root']);D=clone(states[a['phase']]);T,_=product(R,D)
        out['integrated'].append(dict(label=a['label'],phase=a['phase'],solves=[solve(R,T,k,1000) for k in (6,7)]));save('g172_extended.json',out);print('integrated',a['label'],a['phase'],flush=True)
    for r in source['redesign']:
        D=clone(states[r['phase']])
        for a in r['selected']:
            R=clone(a['root']);T,_=product(R,D);solves=[]
            for k in (0,1,2,3,5,6,7):
                q=quota(R,T,k);assert min(q)>=0;solves.append(solve(R,T,k,1000))
            out['redesign'].append(dict(label=r['label'],prefix=a['prefix'],phase=r['phase'],solves=solves));save('g172_extended.json',out);print('redesign',r['label'],a['prefix'],[(x['K'],x['complete'],x['stats']['nodes'],bool(x['witness'])) for x in solves],flush=True)
    return out
if __name__=='__main__':run()
