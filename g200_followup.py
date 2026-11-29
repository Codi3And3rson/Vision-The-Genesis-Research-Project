"""Adaptive cut expansion and recovery tests for the new productive variants."""
from g200_research import *

def refine():
    old={(r['index'],r['step']):r for r in read('g199_recovery_24.json')['rows']};out=[]
    for r in read('g200_recovery.json')['rows']:
        for x in r['rows']:
            if x['status']!='capped':continue
            c=old[(r['index'],r['step'])];A,P=ready(c['A']),ready(c['P']);q=tuple(x['frontier']['quota']);f,reg=frontier6(A,q,1000,1000);assert f==x['frontier'];pr=propagate(f);b=forced_cut(f,reg,P,pr,20000);out.append(dict(index=r['index'],step=r['step'],quota=list(q),cut=b));print('refine',r['index'],q,b['status'],b['states'],flush=True)
    return dict(rows=out)

def new_recovery():
    out=[]
    for r in read('g200_audit.json')['shared']:
        A,P=ready(r['A']),ready(r['P']);rs=[]
        for q in quotas6(species(A),species(P),12):
            f,reg=frontier6(A,q,700,512);pr=un=x=None;status='capped';steps=audit_frontier6(f)
            if f['status']=='saturated':
                pr=propagate(f)
                if pr['status']=='quota_impossible':status='negative'
                else:
                    un=union6(f,pr)
                    if un['status']=='quota_impossible':status='negative'
                    else:
                        x=forced_cut(f,reg,P,pr,1500);status='negative' if x['status']=='bounded_negative' else x['status']
            rs.append(dict(frontier=f,propagation=pr,union=un,cut=x,status=status,audit_steps=steps))
        out.append(dict(index=r['index'],step=r['step'],rows=rs));print('new',r['index'],r['step'],Counter(x['status'] for x in rs),flush=True)
        open('g200_new_recovery.json','w').write(json.dumps(dict(rows=out),separators=(',',':'))+'\n')
    return dict(rows=out)
if __name__=='__main__':
    import sys
    if sys.argv[1]=='refine':
        z=refine();open('g200_refine.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
    else:new_recovery()
