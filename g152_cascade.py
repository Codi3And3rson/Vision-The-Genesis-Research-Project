"""Finite, successor-integrated retirement/readout cascade, unchanged kernel.
All graph edits happen during construction; execution uses only Universe.rewrite.
"""
import collections,itertools,json,random
from pathlib import Path
from g151_turnover import load,sub,normalize,retire,advance
from g144_conditional import install,matching,present,MATCHES,contract
from g145_rendezvous import certificate,native
from g143_guard import clone,wires,cut,same,components

def with_matching(st,order,b):
    p=clone(st)
    for a in order:
        if (a,0) in p.wires:cut(p,(a,0),p.wires[a,0])
    for i,j in MATCHES[b]:p.connect((order[i],0),(order[j],0))
    p.validate();return p

def transform(b,perm):
    return MATCHES.index(tuple(sorted(tuple(sorted((perm[i],perm[j]))) for i,j in MATCHES[b])))

def build(specs,b0,perms,data,seed):
    """specs: same fixed state and ordered quartet per stage; b0 drives all outputs."""
    assert len(specs)==len(perms)
    bs=[b0]
    for perm in perms:bs.append(transform(bs[-1],perm))
    u=clone(data['resource']);resource_ids=set(u.agents);ends=data['ends'];stages=[]
    for i in reversed(range(len(specs))):
        s=specs[i];order=tuple(s['order']);p=with_matching(s['state'],order,bs[i]);perm=perms[i]
        oldids=set(u.agents);u,mp,rr,pp,rp,_,idx=install(p,order,dict(resource=u.state(),ends=[ends[j] for j in perm]));assert idx==bs[i]
        eps=retire(u,rr,1);tapids=[mp[a] for a in order];pids=set(mp.values())|set(eps)
        stage=dict(index=i,template=s['parent'],frontier=s['frontier'],input=bs[i],output=bs[i+1],perm=perm,nominal_branch=MATCHES.index(matching(clone(s['state']),order)),taps=pp,relays=rp,ordered_taps=tapids,relay_agents=rr,parent_ids=sorted(pids-set(tapids)),initial_agents=sorted(set(u.agents)-oldids))
        stages.insert(0,stage)
        if i:
            for a,b in pp:cut(u,(a,0),(b,0))
            ends=[(a,0) for a in tapids]
    u.validate();assert len(components(u))==1
    pending={tuple(q) for s in stages for q in s['taps']+s['relays']};assert len(pending)==6*len(stages)
    proj,deps,topo=certificate(u,pending);assert same(proj,contract(u,pending)) and same(proj,native(u,pending)[0])
    assert same(sub(proj,resource_ids),clone(data['branches'][bs[-1]]['initial']))
    bound=data['branches'][bs[-1]]['root_bound']+2*len(pending)
    covered=set(resource_ids)
    for s in stages:
        ids=set(s['parent_ids']);assert not ids&covered;covered|=ids
        p=sub(proj,ids);assert all((a[0] in ids)==(b[0] in ids) for a,b in wires(proj))
        n=normalize(p,seed+s['index'],2048);assert n['empty'],(s['index'],s['input'],len(n['terminal']['agents']))
        s['projection']=p.state();s['normalization']=n;s['bound']=len(ids)+2*n['hist'].get('gamma-delta',0);bound+=s['bound']
    assert covered==set(proj.agents)
    # Each successor tap's principal strand must traverse precisely its upstream output relay.
    for i,s in enumerate(stages):
        if i==0:assert not any(deps[tuple(q)] for q in s['taps'])
        else:
            prev=stages[i-1];assert all(len(deps[tuple(q)])==1 and next(iter(deps[tuple(q)])) in {tuple(p) for p in prev['relays'][::2]} for q in s['taps'])
    assert all(tuple(q) not in u.active_pairs() for s in stages[1:] for q in s['taps'])
    return dict(root=u.state(),projection=proj.state(),stages=stages,resource_ids=sorted(resource_ids),branches=bs,resource_bound=data['branches'][bs[-1]]['root_bound'],resource_recurrent_ceiling=data['branches'][bs[-1]]['recurrent_maximum'],bound=bound,dependencies=[[q,sorted(ds)] for q,ds in sorted(deps.items())],topological_order=topo)

def trial(row,seed,after=128,hold=0):
    u=clone(row['root']);v=clone(row['projection']);stages=row['stages'];rng=random.Random(seed);pending={tuple(q) for s in stages for q in s['taps']+s['relays']};original=set(pending);dependencies={tuple(q):{tuple(d) for d in ds} for q,ds in row['dependencies']};groups=[set(s['parent_ids']) for s in stages]+[set(row['resource_ids'])];owner={a:i for i,g in enumerate(groups) for a in g};hist=[collections.Counter() for g in groups];events={};trace=[];extinct=[None]*len(stages);peak=len(u.agents);checks=0;native_checks=0;hold_steps=0;ordinary_before_first=[0]*len(stages);first_tap=[None]*len(stages);first_erasure=[None]*len(stages);complete=[None]*len(stages);overlap=0;stageof={tuple(q):i for i,s in enumerate(stages) for q in s['taps']+s['relays']};tapset={tuple(q) for s in stages for q in s['taps']};resource_bound=row['resource_bound'];finish=None
    for j in range(10000):
        opts=u.active_pairs();assert opts
        # Controlled causal blocking: no stage-0 tap is scheduled during this prefix.
        if j<hold:
            assert not set(opts)&original-{tuple(q) for q in stages[0]['taps']},('downstream enabled during blocking',j)
            pool=[q for q in opts if q not in {tuple(p) for p in stages[0]['taps']}]
            if pool:hold_steps+=1
            else:pool=opts;hold=j
        else:pool=opts
        q=rng.choice(pool);n=u.next_id;rule=u.rewrite(*q);trace.append(q);t=j+1
        if q in pending:
            assert rule=='delta-delta' and dependencies[q]<=events.keys();pending.remove(q);events[q]=t;i=stageof[q]
            if q in tapset and first_tap[i] is None:first_tap[i]=t
            if not any(stageof[p]==i for p in pending):complete[i]=t
        else:
            assert not set(q)&{a for p in pending for a in p};i=owner[q[0]];assert owner[q[1]]==i and q in v.active_pairs()
            v.next_id=n;assert advance(v,q,groups[i])==rule;hist[i][rule]+=1
            for a in q:del owner[a]
            for a in range(n,u.next_id):owner[a]=i
            if i<len(stages):
                if first_tap[i] is None:ordinary_before_first[i]+=1
                if rule in ('epsilon-gamma','epsilon-delta','gamma-epsilon','delta-epsilon') and first_erasure[i] is None:first_erasure[i]=t
                if not groups[i] and extinct[i] is None:extinct[i]=t
            if i==len(stages) and pending:overlap+=1
        assert same(contract(u,pending),v);checks+=1
        assert len(u.agents)==len(v.agents)+2*len(pending)
        assert len(u.agents)<=row['bound'];peak=max(peak,len(u.agents))
        assert len(groups[-1])<=resource_bound and all(len(g)<=s['bound'] for g,s in zip(groups,stages))
        if t%32==0 or q in original or t==1:
            assert same(certificate(u,pending)[0],v);assert same(native(u,pending)[0],v);native_checks+=1
        if not pending and not any(groups[:-1]):
            if finish is None:finish=t
            if t>=finish+after:break
    else:raise AssertionError('budget exhausted')
    assert same(u,v) and all(x is not None for x in extinct+complete+first_tap)
    for h,s in zip(hist,stages):assert h==s['normalization']['hist']
    assert set(u.agents)==groups[-1]
    return dict(seed=seed,trace=trace,output=u.state(),peak=peak,projection_checks=checks,native_completion_checks=native_checks,completion=complete,first_tap=first_tap,first_erasure=first_erasure,extinction=extinct,signal_event_times=[[q,t] for q,t in sorted(events.items())],hold_steps=hold_steps,ordinary_before_first=ordinary_before_first,resource_steps=sum(hist[-1].values()),resource_steps_during_signal=overlap,finish=finish,post_finish_steps=after,final_resource_ids=sorted(groups[-1]))

def main():
    survey=load('g152_survey.json');safe=survey['retiregood'];assert len(safe)==4;data=load('g144_branches.json');cores=load('g136_cores.json')['rows'];sources=[]
    for c in cores:
        u=clone(c['min_state']);rng=random.Random(151)
        while not present(u):u.rewrite(*rng.choice(u.active_pairs()))
        sources.append(dict(parent=c['id'],frontier=-1,state=u.state(),order=present(u)[0]))
    rows=[];I=(0,1,2,3);A=(0,2,1,3);B=(0,1,3,2);C=(1,2,0,3)
    def add(specs,b,perms,kind,hold=0):
        seed=152000+len(rows)*19;r=build(specs,b,perms,data,seed);r['kind']=kind;r['trials']=[trial(r,seed+1,hold=hold),trial(r,seed+2)];rows.append(r);print(kind,len(specs),r['branches'],r['bound'],[t['finish'] for t in r['trials']],flush=True)
    # Same intermediate template, same downstream wiring for all three source matchings.
    # The top source is a fixed template in these matched controls; only its two principal wires vary.
    for depth in (2,3,4,6):
        for b in range(3):
            add([safe[0]]+[safe[i%4] for i in range(depth-1)],b,[I]*depth,'matched_copy',hold=128)
    # Nontrivial permutation composition. All downstream stages use the same templates across inputs.
    for depth in (2,3,4,6):
        for b in range(3):add([safe[1]]+[safe[(i+2)%4] for i in range(depth-1)],b,([A,B,C,I]*2)[:depth],'matched_transform')
    # Real recurrent first parent in each of five identities, with the correct original pairing.
    # Keep the input matching of each next template equal to its certified recurrent branch.
    for s in sources:
        for depth in (2,3,4):
            spec=[s]+[safe[(i+2)%4] for i in range(depth-1)];nom=[MATCHES.index(matching(clone(x['state']),tuple(x['order']))) for x in spec]
            perms=[next(p for p in itertools.permutations(range(4)) if transform(nom[i],p)==nom[i+1]) for i in range(depth-1)]+[I]
            add(spec,nom[0],perms,'recurrent_template_chain')
    Path('g152_cascade.json').write_text(json.dumps(dict(rows=rows),indent=2)+'\n');print('rows',len(rows),'trials',sum(len(r['trials']) for r in rows),flush=True)
if __name__=='__main__':main()
