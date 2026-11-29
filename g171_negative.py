"""Compare symbolic searches against complete native ideal endpoints for rewired targets."""
from g171_symbolic import *

def audit_negative():
    rows=[];rng=random.Random(171001)
    for r in load('g169_audit.json')['rows']:
        R=clone(r['root']);q=tuple(r['q']);h,_=quota_wave(R,q);o=Paths(R,h);seen={0};todo=[0];full=[]
        while todo:
            m=todo.pop();c=h.counts(m)
            if c==q:full.append(m)
            for i,e in enumerate(h.events):
                if m>>i&1 or c[e['rule']]>=q[e['rule']] or e['closure']&~m!=1<<i:continue
                n=m|1<<i
                if n not in seen:seen.add(n);todo.append(n)
        if not full:continue
        known=set();examples={}
        for m in full:
            u,_,_=h.replay(R,m);k=o.defect(m);known.add((k,canon(u)));examples.setdefault(k,u)
        negative=None
        for k,u in sorted(examples.items()):
            es=list(wires(u));pairs=list(itertools.combinations(es,2));rng.shuffle(pairs)
            for (a,b),(c,d) in pairs:
                v=clone(u)
                for x,y in ((a,d),(b,c)):v.wires[x]=y;v.wires[y]=x
                v.validate()
                if quota(R,v,k)!=q or (k,canon(v)) in known:continue
                z=solve(R,v,k,10000);assert z['complete'] and z['witness'] is None
                negative=dict(label=r['label'],K=k,q=q,target=v.state(),native_full=len(full),result=z);break
            if negative:break
        if negative:rows.append(negative)
    return dict(seed=171001,rows=rows)
if __name__=='__main__':
    z=audit_negative();save('g171_negative.json',z);print(len(z['rows']),sum(x['result']['stats']['nodes'] for x in z['rows']))
