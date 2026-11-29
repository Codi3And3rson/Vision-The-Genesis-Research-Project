"""Simple structural potential and independent local audit; finite multicut
open-donor regeneration. No claim of returning parent.
"""
from g160_ports import *
from g143_guard import same
from g159_ledger_controls import graft_pair
CL=(1,0,0,0,1,1)
W=tuple(7 if CL[i]==CL[j] else 1 for i,j in KINDS)
def potential3(u):return sum(w*v for w,v in zip(W,signature(u)))
def potential_delta3(v):return sum(w*z for w,z in zip(W,v))
def independent_audit():
    # independent abstract endpoint paths, no native graph or union-find.
    def pairings(xs):
        if not xs:yield (),();return
        a,*rem=xs
        for k in range(-1,len(rem)):
            if k<0:
                for ps,ex in pairings(rem):yield ps,(a,)+ex
            else:
                for ps,ex in pairings(rem[:k]+rem[k+1:]):yield ((a,rem[k]),)+ps,ex
    counters={};vectors={}
    for s,t in ((0,3),(0,0),(3,3)):
        r=TYPES[s][0]+'-'+TYPES[t][0];hist=collections.Counter();vs=set()
        old=[s+1,s+2,t+1,t+2]
        for pairs,ext in pairings(list(range(4))):
            for labs in itertools.product(range(6),repeat=len(ext)):
                before=[(s,t)]+[(old[a],old[b]) for a,b in pairs]+[(old[a],z) for a,z in zip(ext,labs)]
                if s!=t:
                    new=[3,3,0,0];after=[(new[a],new[b]) for a,b in pairs]+[(new[a],z) for a,z in zip(ext,labs)]+[(4,1),(5,1),(4,2),(5,2)]
                else:
                    adj={i:[] for i in range(4)};external=dict(zip(ext,labs));sp=[(0,3),(1,2)] if s==0 else [(0,2),(1,3)]
                    for a,b in list(pairs)+sp:adj[a].append(b);adj[b].append(a)
                    seen=set();after=[]
                    for x in range(4):
                        if x in seen:continue
                        todo=[x];seen.add(x);ends=[]
                        while todo:
                            a=todo.pop()
                            if a in external:ends.append(external[a])
                            for b in adj[a]:
                                if b not in seen:seen.add(b);todo.append(b)
                        assert len(ends) in (0,2)
                        if ends:after.append(tuple(ends))
                v=[0]*len(KINDS)
                for e in before:v[INDEX[tuple(sorted(e))]]-=1
                for e in after:v[INDEX[tuple(sorted(e))]]+=1
                vs.add(tuple(v));p=potential_delta3(v);assert p in ((3,) if s!=t else (-21,-9,3));hist[p//3]+=1
        counters[r]=dict(hist);vectors[r]=vs
    native=load('g160_ports.json')['audit'];assert all(vectors[r]==set(map(tuple,native['signatures'][r])) for r in vectors)
    return dict(hist=counters,signature_counts={r:len(v) for r,v in vectors.items()},checks=sum(sum(h.values()) for h in counters.values()))

def new_bounds():
    out=[]
    for r in load('g136_cores.json')['rows']:
        d=clone(r['min_state']);n=len(d.agents);h=sum(CL[TYPES.index((d.agents[a],i))]==CL[TYPES.index((d.agents[b],j))] for (a,i),(b,j) in wires(d));p=potential3(d);assert p==3*(n//2+2*h)
        g=sum(x=='gamma' for x in d.agents.values());k=n-g;L=p//3;M=(L+n//2)//2;assert 2*M-n//2==L
        out.append(dict(id=r['id'],population=n,same_class_wires=h,lower_bound=L,mixed=M,gamma_ann=(M-g)//2,delta_ann=(M-k)//2))
    return out

def prepare_inverse(base,groups):
    # G-157 inverse modules, standalone native construction with known local boundary.
    u=Universe(capacity=10000,fuel=1000000);mp={};labels={};mods=[];used={a for q in groups for a in q}
    for a,sp in sorted(base.agents.items()):
        if a not in used:
            b=u.new_agent(sp);labels[a]=b;mp.update({(a,i):(b,i) for i in range(3)})
    for a,b in groups:
        sp=base.agents[a];assert sp==base.agents[b];other='gamma' if sp=='delta' else 'delta';A,B,X,Y=[u.new_agent(s) for s in ('gamma','delta',other,other)];u.connect((A,0),(B,0))
        if sp=='delta':
            u.connect((B,1),(X,0));u.connect((B,2),(Y,0));m={(a,0):(A,1),(b,0):(A,2),(a,1):(X,2),(a,2):(Y,2),(b,1):(X,1),(b,2):(Y,1)}
        else:
            u.connect((A,1),(X,0));u.connect((A,2),(Y,0));m={(a,0):(B,1),(b,0):(B,2),(a,1):(X,1),(a,2):(Y,1),(b,1):(X,2),(b,2):(Y,2)}
        mp.update(m);mods.append((a,b,sp,A,B,X,Y))
    for a,b in wires(base):u.connect(mp[a],mp[b])
    return u,labels,mods

def graft_many(q,d,marks,edges,flips):
    v,(Q,O)=product(q,d);qm=dict(zip(sorted(q.agents),sorted(Q)));dm=dict(zip(sorted(d.agents),sorted(O)));T=sub(v,O)
    for w,e,f in zip(marks,edges,flips):
        a,b=[(qm[x],i) for x,i in w];x,y=[(dm[t],i) for t,i in e];cut(v,a,b);cut(v,x,y)
        if f:x,y=y,x
        v.connect(a,x);v.connect(b,y)
    return v,qm,O,T

def choose_cuts(u,k,rng):
    es=wires(u)
    for _ in range(1000):
        chosen=rng.sample(es,k);v=clone(u)
        for e in chosen:cut(v,*e)
        if len(components(v))==1:return chosen
    raise AssertionError('cut selection')

def case(core,d,k,age,seed):
    rng=random.Random(seed);shell=clone(core['min_state']);es=choose_cuts(d,k,rng);ws=choose_cuts(shell,k,rng);flips=[rng.randrange(2) for _ in es];target,sm,Donor,_=graft_many(shell,d,ws,es,flips);assert len(components(target))==1
    # Synthesize exact donor-bearing target from a finite inverse module stock.
    groups=[]
    for sp in ('gamma','delta'):
        a=sorted(x for x in Donor if target.agents[x]==sp);rng.shuffle(a);groups+=list(zip(a[::2],a[1::2]))
    groups=rng.sample(groups,(12-age)//2)
    # also replace two shell agents so all cases contain genuine construction
    a=sorted(x for x in set(target.agents)-Donor if target.agents[x]=='gamma');groups.append(tuple(rng.sample(a,2)))
    q,labels,mods=prepare_inverse(target,groups)
    old=set(labels.values());old_new_d={labels[x] for x in Donor if x in labels}
    # Put one guard per old donor cut, each mark closes under the native rule.
    marks=[];guards=[]
    for w in rng.sample(wires(q),k):
        p,mark=graft_pair(q,w);guards.append(p);marks.append(mark)
    prev=q.state();u,qm,O,D=graft_many(q,d,marks,es,[rng.randrange(2) for _ in es]);root=u.state();assert len(components(u))==1
    labels={a:qm[b] for a,b in labels.items()};old_new_d={qm[x] for x in old_new_d};trace=[];pot=[];peak=len(u.agents);remaining=list(guards);live=set(O);steps=[]
    def step(p):
        nonlocal peak
        a=potential3(u);r=u.rewrite(*p);z=potential3(u)-a;assert z in ((3,) if r=='gamma-delta' else (3,-9,-21));pot.append(z//3);trace.append(p);peak=max(peak,len(u.agents));return r
    rng.shuffle(remaining)
    for p in remaining:assert step(tuple(qm[x] for x in p))=='delta-delta';steps.append(len(trace))
    assert len(components(u))==2 and same(sub(u,O),D)
    # Native construction of the fresh open donor, including mixed-age cases.
    rng.shuffle(mods)
    for a,b,sp,A,B,X,Y in mods:
        n=u.next_id;assert step((qm[A],qm[B]))=='gamma-delta';off=0 if sp=='delta' else 2;labels[a]=n+off;labels[b]=n+off+1
        pairs=[(qm[X],n+2-off),(qm[Y],n+3-off)];rng.shuffle(pairs)
        for p in pairs:assert step(p) in ('gamma-gamma','delta-delta')
    R=sub(u,set(u.agents)-O);assert verify_mapping(target,R,labels);fresh={labels[a] for a in Donor};assert len(fresh&set(clone(root).agents))==age;assert fresh&set(clone(root).agents)==old_new_d
    # Extract the fresh donor and bypass its missing edges to reconstruct shell.
    T=sub(R,fresh);ds=dict(zip(sorted(d.agents),sorted(Donor)));dm={a:labels[b] for a,b in ds.items()};closed=clone(T)
    missing=[]
    for a,b in wires(d):
        x,y=(dm[a[0]],a[1]),(dm[b[0]],b[1]);
        if closed.wires.get(x)!=y:closed.connect(x,y);missing.append(edge(x,y))
    assert len(missing)==k and verify_mapping(d,closed,dm);shell2=bypass(R,fresh,closed);assert verify_mapping(shell,shell2,{a:labels[b] for a,b in sm.items()})
    assert mapping(clone(root),R) is None # finite stock consumed
    # Graft/assembly ends at an open donor; a separate selected closure control
    # runs on the older detached donor only, proving its own renewal.
    fin=u.state();post=[];turn=None
    v=sub(u,O);initial=set(v.agents)
    for j in range(128):
        p=rng.choice(v.active_pairs());v.rewrite(*p);post.append(p);assert 12<=len(v.agents)<=52
        if turn is None and not initial&set(v.agents):turn=j+1
    assert turn is not None
    return dict(core=core['id'],cuts=k,older_fresh=age,seed=seed,root=root,trace=trace,final=fin,old_donor_ids=sorted(O),fresh_donor_ids=sorted(fresh),fresh_mapping=dm,shell=shell.state(),shell_map={a:labels[b] for a,b in sm.items()},target=target.state(),target_mapping=labels,missing=missing,release_step=k,peak=peak,potential_steps=pot,post=post,turnover=turn,remaining=len(R.agents),initial=len(clone(root).agents),returned=False)

def run():
    rows=load('g136_cores.json')['rows'];d=clone(rows[2]['min_state']);results=[]
    for i,r in enumerate(rows):
        for k in range(1,5):
            for age in (0,4,8,12):results.append(case(r,d,k,age,160000+i*100+k*10+age))
    stats=dict(trials=len(results),native_steps=sum(len(r['trace']) for r in results),continuation_steps=sum(len(r['post']) for r in results),cuts=sum(r['cuts'] for r in results),fresh_new=sum(12-r['older_fresh'] for r in results),fresh_older=sum(r['older_fresh'] for r in results),returns=sum(r['returned'] for r in results))
    data=dict(independent=independent_audit(),bounds=new_bounds(),stats=stats,rows=results);save('g160_closure.json',data);print(data['independent']);print(data['bounds']);print(stats)
if __name__=='__main__':run()
