"""Adaptive exact native cut searches for the five capped 24-step quotas."""
from g199_recovery import *

def run():
    out=[]
    for r in read('g199_recovery_24.json')['rows']:
        for x in r['rows']:
            if x['status']!='capped':continue
            A,P=ready(r['A']),ready(r['P']);q=x['frontier']['quota'];f,reg=frontier6(A,q,800,768);assert f==x['frontier'];pr=propagate(f);assert pr==x['propagation']
            cut=exact_cut(f,reg,P,pr,20000);out.append(dict(index=r['index'],step=r['step'],quota=q,cut=cut));print(r['index'],q,cut['status'],cut['states'],flush=True)
    return dict(rows=out)
if __name__=='__main__':
    z=run();open('g199_refine.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
