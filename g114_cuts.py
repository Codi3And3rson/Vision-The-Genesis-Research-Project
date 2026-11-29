"""Direct labeled dependency paths, no subset search or native rewrite in cuts()."""
from g113_algebra import *
from g113_cooperate import trap

def cuts(u):
    assert not passive(u)[0]
    pairs=u.active_pairs();root={a:p for p in pairs for a in p};mate={};starts=[]
    for a in u.agents:
        if a not in root:starts.append(((a,0),frozenset()))
    for a,b in pairs:
        if u.agents[a]==u.agents[b]:
            for i,j in ((1,2),(2,1)) if u.agents[a]=='gamma' else ((1,1),(2,2)):
                mate[a,i]=(b,j);mate[b,j]=(a,i)
        else:
            for a0 in (a,b):
                for i in (1,2):starts.append(((a0,i),frozenset([(a,b)])))
    raw=[];c=Counter(starts=len(starts));cert=[]
    for start,req in starts:
        x=start;labels=set(req);seen=set();trace=[]
        while True:
            if x in seen:kind='cycle';break
            seen.add(x);trace.append(x);c['trace_steps']+=1;q=u.wires.get(x)
            if q is None:kind='free';break
            if q in mate:
                labels.add(root[q[0]]);x=mate[q];continue
            if q[0] in root or q[1]==0:kind=None;break
            x=(q[0],0)
        if kind:
            assert labels
            raw.append(frozenset(labels));cert.append(dict(start=start,kind=kind,trace=trace,required=sorted(labels)))
    unique=set(raw);mins=sorted((x for x in unique if not any(y<x for y in unique)),key=lambda x:(len(x),sorted(x)))
    c['raw']=len(raw);c['minimal']=len(mins)
    return mins,cert,c

def weight(cert,batch):
    b=frozenset(batch)
    return sum(frozenset(map(tuple,r['required']))<=b for r in cert)

def exhaustive(u,cert=None):
    bad=[];c=Counter()
    for b in subsets(u.active_pairs()):
        c['subsets']+=1
        v,_=predict(u,b);c['evaluated']+=1
        w=sum(len(x['basin']) for x in obstruction(v))
        if cert is not None:
            assert weight(cert,b)==w;c['weight_checks']+=1
        if w and not any(x<=frozenset(b) for x in bad):bad.append(frozenset(b))
    return set(bad),c

def survey():
    from g111_validate import records
    sources=[(name,i,r) for name,i,r in records() if len(r['initial']['agents'])<=4 or i%5==0]
    sources += [('target',i,r) for i,r in enumerate(read('g112_target.json')['rows']) if i%5==0]
    c=Counter();rows=[]
    for name,i,r in sources:
        u=clone(r['initial'])
        if len(u.active_pairs())<2:continue
        m,cert,s=cuts(u);expected,e=exhaustive(u,cert);assert set(m)==expected,(name,i,m,expected)
        c['roots']+=1;c.update(s);c.update(e)
        for b in m:c['arity_'+str(len(b))]+=1
        if any(len(b)>=2 for b in m):rows.append(dict(source=name,index=i,minimal=[sorted(b) for b in m],certificates=cert))
    fam=[]
    for hybrid in (False,True):
        for k in (1,2,3,4,8,16,32,64,128,256):
            u,ps=trap(k,hybrid);m,cert,s=cuts(u);assert m==[frozenset(ps)]
            v=clone(u)
            for p in ps:v.rewrite(*p)
            assert len(passive(v)[0])==1
            if k<=32:
                for p in ps:
                    v=clone(u)
                    for q in ps:
                        if q!=p:v.rewrite(*q)
                    assert not passive(v)[0];c['family_proper_native']+=1
            fam.append(dict(hybrid=hybrid,k=k,arity=len(ps),trace_steps=s['trace_steps'],certificates=cert,initial=u.state()))
    return dict(stats=dict(c),rows=rows,families=fam)
if __name__=='__main__':
    r=survey();write('g114_cuts.json',r);print(r['stats'],flush=True)
