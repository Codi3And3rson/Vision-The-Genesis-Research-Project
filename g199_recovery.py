"""Persistent sibling conditioned recovery with all six rule quotas."""
from g199_audit import *

def run(horizon=16):
    out=[]
    for r in read('g199_audit.json')['shared']:
        A,P=ready(r['A']),ready(r['P']);rows=solve6(A,P,horizon,*( (600,512,600) if horizon==16 else (800,768,1000) ));st=Counter(x['status'] for x in rows);steps=sum(audit_frontier6(x['frontier']) for x in rows)
        for x in rows:
            if x['status']=='hit':
                v=Universe.from_state(x['frontier']['initial']);
                for p in x['cut']['hit']['trace']:v.rewrite(*p)
                assert canon(v)==canon(P)
        out.append(dict(index=r['index'],step=r['step'],A=r['A'],P=r['P'],horizon=horizon,rows=rows,audit_steps=steps));print(r['index'],r['step'],dict(st),'frontier steps',steps//2,flush=True)
    return dict(rows=out)

if __name__=='__main__':
    import sys
    h=int(sys.argv[1]) if len(sys.argv)>1 else 16
    z=run(h);open('g199_recovery'+('' if h==16 else '_'+str(h))+'.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
