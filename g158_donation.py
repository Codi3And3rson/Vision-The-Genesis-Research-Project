"""Positive donor fission controls and survivor-wire invariants.
Prepared finite precursor, not returning constructor. No graph edit after init.
"""
from g158_inverse import *
from g157_precursor import Partial
from g143_guard import product,insert,discharge,same
from g155_ledger import minimum_events

def old_edges(u,O):return {p for p in wires(u) if p[0][0] in O and p[1][0] in O}
def cross_edges(u,O):return {p for p in wires(u) if (p[0][0] in O)!=(p[1][0] in O)}
def audit(root,trace,O,final):
    v=clone(root);O=set(O);stats=collections.Counter();locked={};initial=old_edges(v,O);cut0=len(cross_edges(v,O));assert O<=set(v.agents)
    for p in trace:
        assert not set(p)&O
        before=old_edges(v,O);s=tuple(v.agents[a] for a in p);n=v.next_id
        # A surviving old port with an attached principal of a consumed agent
        # is impossible; a mixed auxiliary neighbor becomes permanently locked.
        for a in p:
            for i in range(3):
                b=v.wires.get((a,i))
                if b and b[0] in O:
                    assert i!=0
                    if s[0]!=s[1]:locked[b]=((a,i),None)
        rule=v.rewrite(*p);after=old_edges(v,O);assert before<=after;gained=len(after-before)
        assert gained<= (2 if s[0]==s[1] else 0);stats['old_edges_created']+=gained;stats['steps']+=1
        for b,(a,old) in list(locked.items()):
            e=v.wires[b]
            if old is None:assert e[1]==0 and e[0]>=n;locked[b]=(a,e);stats['mixed_traps']+=1
            else:assert e==old
        stats['persistent_lock_checks']+=len(locked)
    assert same(v,final);assert initial<=old_edges(v,O);assert all(v.wires[b]==e for b,(a,e) in locked.items())
    if O and not cross_edges(v,O):
        assert not locked and cut0%2==0;assert len(old_edges(v,O))-len(initial)==cut0//2;assert cut0<=4*sum(clone_step_types(root,trace).get(s,0) for s in ('gamma-gamma','delta-delta'))
        stats['closed_old_daughters']+=1;stats['initial_donor_cut_edges']+=cut0
    return dict(stats),len(initial),len(old_edges(v,O)),cut0

def clone_step_types(root,trace):
    u=clone(root);c=collections.Counter()
    for p in trace:c[u.rewrite(*p)]+=1
    return c

def run():
    rng=random.Random(158087);cores=load('g136_cores.json')['rows'];D=cores[2];rows=[];stats=collections.Counter()
    for r in cores:
        for old_count in (0,2,4,6,8,10,12):
            for rep in range(4):
                base,parts=product(clone(r['min_state']),clone(D['min_state']));P,T=parts;groups=[]
                for part in parts:
                    q=[]
                    for sp in ('gamma','delta'):
                        z=sorted(a for a in part if base.agents[a]==sp);rng.shuffle(z);q+=list(zip(z[::2],z[1::2]))
                    if part==P:groups+=q
                    else:groups+=rng.sample(q,(12-old_count)//2)
                o=Partial(base,groups);u=o.u;cs=components(u);assert len(cs)==2
                old={a for a,t in o.labels.items() if t in T};assert len(old)==old_count
                # Native bridge joins a single wire from each prepared compartment.
                w1,w2=[rng.choice([w for w in wires(u) if w[0][0] in c]) for c in cs];kind=('direct_delta','direct_gamma','latent_delta','latent_gamma')[rep];g=insert(u,w1,w2,kind);guard=set(g['ids']);root=u.state();assert len(components(u))==1
                trace=[];peak=len(u.agents);bound=r['maximum']+D['maximum']+4*len(groups)+(6 if rep>=2 else 2);checks=0
                def check():
                    nonlocal checks
                    v,_,_=discharge(u,guard);o.u=v;o.check();o.u=u;checks+=1;assert len(u.agents)<=bound
                check()
                while o.special() or guard:
                    active=set(u.active_pairs());q=rng.choice(sorted(active & o.special() | {q for q in active if set(q)<=guard}));trace.append(q)
                    if set(q)<=guard:
                        n=u.next_id;u.rewrite(*q);guard.difference_update(q);guard.update(range(n,u.next_id))
                    else:o.step(q)
                    peak=max(peak,len(u.agents));check()
                assert not guard and len(components(u))==2 and same(o.shadow,base)
                parent={a for a,t in o.labels.items() if t in P};daughter={a for a,t in o.labels.items() if t in T};assert set(u.agents)==parent|daughter and not parent&daughter;assert set(u.agents)&set(clone(root).agents)==old
                assert verify_mapping(sub(base,P),sub(u,parent),{t:a for a,t in o.labels.items() if t in P});assert verify_mapping(sub(base,T),sub(u,daughter),{t:a for a,t in o.labels.items() if t in T})
                st,ei,ef,c0=audit(root,trace,old,u);stats.update(st);stats['trials']+=1;stats['projection_checks']+=checks;stats['native_born_parent_agents']+=len(parent);stats['older_daughter_agents']+=len(old)
                end=u.state();continuation=[]
                # Independent renewal of each product with separate schedules.
                for part,core in ((parent,r),(daughter,D)):
                    v=sub(u,part);initial=set(v.agents);t=[];turn=None
                    for j in range(128):
                        q=rng.choice(v.active_pairs());v.rewrite(*q);t.append(q);assert core['minimum']<=len(v.agents)<=core['maximum']
                        if turn is None and not(initial&set(v.agents)):turn=j+1
                    assert turn is not None;stats['continuation_steps']+=len(t);continuation.append(dict(ids=sorted(part),trace=t,turnover=turn,final=v.state()))
                rows.append(dict(parent=r['id'],old=len(old),root=root,trace=trace,final=end,parent_ids=sorted(parent),daughter_ids=sorted(daughter),donor_ids=sorted(old),parent_map={t:a for a,t in o.labels.items() if t in P},daughter_map={t:a for a,t in o.labels.items() if t in T},groups=groups,guard_kind=kind,initial_old_edges=ei,final_old_edges=ef,initial_cut=c0,peak=peak,bound=bound,continuation=continuation,stats=st))
    return dict(stats=dict(stats),rows=rows)

def bounds():
    out=[]
    for r in load('g136_cores.json')['rows']:
        d=clone(r['min_state']);p=collections.Counter(d.agents.values());b=minimum_events(p['gamma'],p['delta']);A=b['gamma_annihilations']+b['delta_annihilations'];e=len(wires(d));out.append(dict(id=r['id'],**b,daughter_edges=e,minimum_preexisting_daughter_edges=max(0,e-2*A),maximum_initial_cut=4*A,minimum_parent_agents=len(d.agents)+2))
    return out
if __name__=='__main__':
    z=run();z['bounds']=bounds();dump('g158_donation.json',z);print(z['stats']);print(z['bounds'])
