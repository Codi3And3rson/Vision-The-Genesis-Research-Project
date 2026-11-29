"""Finite second-stage donor assembly with native-born release machinery.
Both old and new donors detach, leaving bounded shell. Prepared stock consumed.
"""
from g160_saturation import *

def case(r,d,k,age,seed):
    rng=random.Random(seed);base,parts=product(clone(r['min_state']),d);S,D=parts;target=clone(base)
    # Choose matching homogeneous cut classes with connected retained cores.
    de=[w for w in wires(base) if w[0][0] in D and cls(base,w[0])==cls(base,w[1])];se=[w for w in wires(base) if w[0][0] in S and cls(base,w[0])==cls(base,w[1])]
    for _ in range(1000):
        es=rng.sample(de,k);ss=[]
        for e in es:
            opts=[w for w in se if w not in ss and cls(base,w[0])==cls(base,e[0])]
            if not opts:break
            ss.append(rng.choice(opts))
        if len(ss)!=k:continue
        test=clone(base)
        for e in es+ss:cut(test,*e)
        if len(components(test))==2:break
    else:raise AssertionError('no cut set')
    guards=[]
    for w,e in zip(ss,es):
        kind='direct_delta' if cls(base,w[0])==0 else 'direct_gamma';g=insert(target,w,e,kind);guards.append(tuple(g['ids']))
    assert len(components(target))==1
    groups=list(guards);dg=[]
    for sp in ('gamma','delta'):
        a=sorted(x for x in D if target.agents[x]==sp);rng.shuffle(a);dg+=list(zip(a[::2],a[1::2]))
    groups+=rng.sample(dg,(12-age)//2)
    q,labels,mods=prepare_inverse(target,groups);mark=[];old_guard=[];old_edges=choose_cuts(d,k,rng)
    for w in rng.sample(wires(q),k):
        p,m=graft_pair(q,w);old_guard.append(p);mark.append(m)
    u,qm,O,old_d=graft_many(q,d,mark,old_edges,[rng.randrange(2) for _ in range(k)]);root=u.state();assert len(components(u))==1
    labels={a:qm[b] for a,b in labels.items()};trace=[];peak=len(u.agents);counts=collections.Counter();pot=[]
    def step(p):
        nonlocal peak
        pre=potential3(u);rule=u.rewrite(*p);trace.append(p);counts[rule]+=1;pot.append((potential3(u)-pre)//3);peak=max(peak,len(u.agents));return rule
    rng.shuffle(old_guard)
    for p in old_guard:assert step(tuple(qm[x] for x in p))=='delta-delta'
    assert same(sub(u,O),old_d) and len(components(u))==2;first=len(trace)
    rng.shuffle(mods)
    for a,b,sp,A,B,X,Y in mods:
        n=u.next_id;assert step((qm[A],qm[B]))=='gamma-delta';off=0 if sp=='delta' else 2;labels[a]=n+off;labels[b]=n+off+1
        ps=[(qm[X],n+2-off),(qm[Y],n+3-off)];rng.shuffle(ps)
        for p in ps:assert step(p) in ('gamma-gamma','delta-delta')
    R=sub(u,set(u.agents)-O);assert verify_mapping(target,R,labels);fresh={labels[x] for x in D};born_guards={labels[x] for p in guards for x in p};assert not born_guards&set(clone(root).agents);assert len(fresh&set(clone(root).agents))==age
    assembled=u.state();ready=len(trace);rng.shuffle(guards)
    for p in guards:step(tuple(labels[x] for x in p));assert pot[-1]==1
    assert len(components(u))==3;assert verify_mapping(base,sub(u,set(u.agents)-O),{x:labels[x] for x in base.agents});assert same(sub(u,O),old_d)
    fin=u.state();post=[]
    for ids,lo,hi in ((O,12,52),(fresh,12,52),({labels[x] for x in S},r['minimum'],r['maximum'])):
        v=sub(u,ids);old=set(v.agents);turn=None;ts=[]
        for i in range(128):
            p=rng.choice(v.active_pairs());v.rewrite(*p);ts.append(p);assert lo<=len(v.agents)<=hi
            if turn is None and not(old&set(v.agents)):turn=i+1
        assert turn is not None;post.append(dict(ids=sorted(ids),trace=ts,turnover=turn))
    return dict(core=r['id'],cuts=k,older_fresh=age,root=root,trace=trace,first_release=first,assembled=assembled,assembly_step=ready,final=fin,older_donor_ids=sorted(O),new_donor_ids=sorted(fresh),new_release_ids=sorted(born_guards),shell_ids=sorted(labels[x] for x in S),peak=peak,counts=dict(counts),potential_steps=pot,continuations=post,seed=seed,returned=False)

def run():
    cores=load('g136_cores.json')['rows'];d=clone(cores[2]['min_state']);rows=[]
    for i,r in enumerate(cores):
        for k in range(1,5):
            for age in (0,4,8,12):rows.append(case(r,d,k,age,160500+i*100+k*10+age))
    st=dict(trials=len(rows),construction_steps=sum(len(r['trace']) for r in rows),new_release_agents=sum(len(r['new_release_ids']) for r in rows),second_release_steps=sum(r['cuts'] for r in rows),continuation_steps=sum(len(p['trace']) for r in rows for p in r['continuations']),fresh_new=sum(12-r['older_fresh'] for r in rows),fresh_old=sum(r['older_fresh'] for r in rows));z=dict(stats=st,rows=rows);save('g160_successor.json',z);print(st)
if __name__=='__main__':run()
