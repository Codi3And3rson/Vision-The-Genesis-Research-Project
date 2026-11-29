"""Iterative conflict learning; endpoint decisions use inherited exact solver."""
from g174_deficit import *
CAP=3000

def extract_core(C):
    A=Compatibility(C)
    keys=sorted((k for k,v in C.target.items() if v and k[0]!='rule'),key=lambda k:(len(C.groups[k])/C.target[k],len(C.groups[k]),k))
    d={}
    for k in keys[:12]:
        d[k]=C.target[k];z=A.check(d,CAP)
        if z['status']=='excluded':
            m=minimal(A,d,CAP)
            return dict(core=m['core'],relax=m['relax'],minimal=m['minimal'])
        if z['status']=='capped':break
    return None

def score(C,bank):
    d={}
    for b in bank:
        for k,v in demands(b['core']).items():
            if C.target[k]:d[k]=max(d.get(k,0),min(v,C.target[k]))
    keys=sorted(d,key=lambda k:(len(C.groups[k])/d[k],k))[:5]
    d={k:d[k] for k in keys}
    z=deficit(Compatibility(C),d,30,600)
    return z,d

def outcome(z):return 'witness' if z['witness'] else 'negative' if z['complete'] else 'capped'

def rank(b):
    z=b['score'];mass=sum(v for _,v in b['probe']);return (z['status']!='exact',z.get('deficit',z.get('lower',0))/max(1,mass),-mass,b['index'])

def run():
    states,_=phase_states();D=clone(states[31]);out=[];rng=random.Random(175)
    for r in load('g174_design.json')['rows']:
        bank=[dict(core=dict(demands=r['base_core']))];training=[];pending=[]
        for i,b in enumerate(r['candidates']):
            if i in r['selected']:
                P=clone(b['root']);T,_=product(P,D);C=Constraints(P,T,4);z=extract_core(C)
                if z:
                    for w in z['relax']:
                        if w['status']=='reachable':replay(C,P,w)
                    bank.append(z)
                training.append(dict(index=i,learned=z))
            else:pending.append(i)
        rows=[]
        baseline=rng.sample(pending,min(2,len(pending)))
        for i in pending:
            P=clone(r['candidates'][i]['root']);T,_=product(P,D);C=Constraints(P,T,4);z,d=score(C,bank)
            if z['status']=='exact':replay(C,P,z['witness'])
            s=C.solve(P,T,4,10000)
            rows.append(dict(index=i,score=z,probe=list(d.items()),endpoint=s))
        guided=[b['index'] for b in sorted(rows,key=rank)[:2]]
        learned=[]
        for i in guided:
            P=clone(r['candidates'][i]['root']);T,_=product(P,D);C=Constraints(P,T,4);z=extract_core(C)
            if z:
                for w in z['relax']:
                    if w['status']=='reachable':replay(C,P,w)
                bank.append(z)
            learned.append(dict(index=i,learned=z))
        new=[];seen={canon(clone(b['root'])) for b in r['candidates']}
        for attempt in range(30):
            i=rng.choice(guided);u=clone(r['candidates'][i]['root']);tr=[];n=rng.choice((1,2,3,4))
            for _ in range(n):
                ps=sorted(u.active_pairs())
                if not ps:break
                p=rng.choice(ps);u.rewrite(*p);tr.append(p)
                if len(components(u))!=1:break
            if len(tr)!=n or len(components(u))!=1:continue
            c=canon(u)
            if c in seen:continue
            seen.add(c);T,_=product(u,D);C=Constraints(u,T,4);z,d=score(C,bank)
            if z['status']=='exact':replay(C,u,z['witness'])
            s=C.solve(u,T,4,10000)
            new.append(dict(parent=i,trace=tr,root=u.state(),score=z,probe=list(d.items()),endpoint=s))
            if len(new)==3:break
        out.append(dict(label=r['label'],training=training,heldout=rows,guided=guided,baseline=baseline,learned=learned,new=new))
        save('g175_results.json',dict(rows=out));print(r['label'],len(training),len(rows),guided,baseline,len(new),[outcome(b['endpoint']) for b in rows+new],flush=True)
    return out
if __name__=='__main__':run()
