"""G102: screened forward/inverse synthesis. Every negative proof is replayable.
Reverse-only rejection never claims target growth. Forward truncation is explicit.
Ancestral induced embedding turns a native path into a new pumping certificate.
"""
from collections import Counter,deque
from itertools import combinations
from pathlib import Path
import random,json
from genesis_kernel import Universe,ARITY
from g064_recurrence import canon,rooted,verify_mapping
from g095_cycle_growth import directed_cycle,round_step
from g096_pumping import embedding,replay
from g099_mutual import CAT,match,kind
from g101_invariant import full_inverse,freeports,fresh,fork,path_between
from g101_inverse import targets
from g097_synthesis import generate
from g101_mutations import candidates

def read(f):return json.loads(Path(f).read_text())
def write(f,d):Path(f).write_text(json.dumps(d,separators=(',',':'))+'\n')
def connected(u):return bool(u.agents) and len(rooted(u,min(u.agents))[1])==len(u.agents)
# Deduplicate by actual motif topology; choose first verified sequence.
CATALOG=[];seen=set()
for e in CAT:
    a=fresh(e['patch']);k=canon(a)
    if k in seen:continue
    seen.add(k);w=fork(a)
    for p in e['pairs']:w.rewrite(*p)
    assert embedding(a,w) and len(w.agents)>len(a.agents)
    CATALOG.append(e)

def screen(u):
    cy=directed_cycle(u)
    if cy:return dict(type='cycle',cycle=cy)
    roots=[x for p in u.active_pairs() if kind(u,p)=={'gamma','delta'} for x in p if u.agents[x]=='gamma']
    for i,e in enumerate(CATALOG):
        m=match(u,e,roots)
        if m:return dict(type='catalogue',index=i,mapping=m)
    return None

def replay_cert(u,w,rounds=4):
    u=fresh(u.state());n=len(u.agents)
    if w['type']=='cycle':
        cy=w['cycle'];k=len(cy)
        for _ in range(rounds):cy,_=round_step(u,cy)
        assert len(u.agents)==n+2*k*rounds
        return 2*k
    if w['type']=='catalogue':
        e=CATALOG[w['index']];m={int(k):v for k,v in w['mapping'].items()};patch=e['patch'];ps=e['pairs']
    else:
        patch=w['patch'];ps=w['pairs'];m={int(k):v for k,v in w['context_mapping'].items()}
    a=fresh(patch);v=fork(a)
    for p in ps:v.rewrite(*p)
    assert embedding(a,v) and len(v.agents)>len(a.agents)
    # Observer capacity enlarged, never changes graph semantics.
    u.capacity=max(512,n+rounds*(len(v.agents)-len(a.agents))+32)
    z=replay(u,patch,ps,rounds,m);return z['increment']

def ancestral(u,ancestors):
    """Connected ancestor embedded in larger descendant: its actual native path pumps.
    Ancestors entries (state, suffix pairs). The path is wholly within ancestor world.
    """
    for s,ps in ancestors:
        a=fresh(s)
        if len(a.agents)>=len(u.agents) or not connected(a):continue
        m=embedding(a,u)
        if m:return dict(type='ancestral',patch=s,pairs=ps,context_mapping=m,increment=len(u.agents)-len(a.agents))
    return None

def inverse_frontier(t,bound=24,depth=2,beam=3):
    root=canon(t);f=freeports(t);front=[(t,[])];rev={};c=Counter();witnesses=[]
    for d in range(1,depth+1):
        nxt={}
        for u,tail in front:
            cs,ic=full_inverse(u);c['verified_predecessors']+=len(cs);c['labelled_generated']+=sum(v for k,v in ic.items() if k.startswith('labelled_'))
            for k,(v,p,mode) in cs.items():
                assert freeports(v)==f
                if len(v.agents)>bound:c['population_omitted']+=1;continue
                h=screen(v)
                if h:
                    c['pump_'+h['type']]+=1
                    if len(witnesses)<3:witnesses.append(dict(state=v.state(),witness=h,target=u.state(),pair=p,mode=mode))
                    continue
                chain=[canon(u)]+tail
                rev.setdefault(k,{})[d]=chain;nxt.setdefault(k,(v,chain));c['retained_records']+=1
        # Deterministic small beam for further inverse expansion; all one-step keys retained.
        vals=sorted(nxt.items(),key=lambda z:(len(z[1][0].agents),len(z[1][0].active_pairs()),z[0]))
        front=[v for _,v in vals[:beam]];c['beam_omitted']+=max(0,len(vals)-beam) if d<depth else 0
    return rev,dict(c),witnesses

def audit(s,depth=16,bound=24,limit=80,reverse_depth=2):
    t=fresh(s);root=canon(t);f=freeports(t)
    # Inverse screen performed even when forward root fails, for separate metrics.
    rev,ic,iw=inverse_frontier(t,bound,reverse_depth)
    q=deque([(t,[],[t.state()],[])]);visited={(root,0)};c=Counter();returns=[];counterexamples=[];closed=True
    while q:
        u,keys,states,ps=q.popleft();d=len(ps);k=canon(u);c['states']+=1
        h=screen(u)
        if h is None and d:
            h=ancestral(u,[(a,ps[i:]) for i,a in enumerate(states[:-1])])
        if h:
            c['pump_'+h['type']]+=1
            if len(counterexamples)<4:counterexamples.append(dict(prefix=ps,terminal=u.state(),witness=h))
            closed=False;continue
        if not u.active_pairs():
            c['normal_forms']+=1;closed=False
            if not any(w['witness'] is None for w in counterexamples):counterexamples.append(dict(prefix=ps,terminal=u.state(),witness=None))
            continue
        for rd,tail in rev.get(k,{}).items():
            L=d+rd
            if L<8 or L%4:continue
            end,seq,rs,peak=path_between(t,keys+tail)
            assert canon(end)==root and Counter(rs)=={'gamma-delta':L//2,'gamma-gamma':L//4,'delta-delta':L//4}
            # Every intermediate state along joined suffix must pass screen too.
            v=fork(t);bad=False
            for p in seq:
                v.rewrite(*p)
                if screen(v):bad=True;break
            if bad:c['join_rejected']+=1;continue
            c['joins']+=1
            if len(returns)<4:returns.append(dict(pairs=seq,length=L,peak=peak))
        if d==depth:c['depth_omitted']+=1;closed=False;continue
        for p in u.active_pairs():
            v=fork(u);v.rewrite(*p);c['edges']+=1;vf=freeports(v);assert vf<=f
            if vf<f:c['free_loss_pruned']+=1;closed=False;continue
            if len(v.agents)>bound:c['overflow_edges']+=1;closed=False;continue
            key=canon(v);keyd=(key,d+1)
            if keyd in visited:continue
            if len(q)>=limit:c['queue_omitted']+=1;closed=False;continue
            visited.add(keyd);q.append((v,keys+[key],states+[v.state()],ps+[p]))
    return dict(parameters=dict(depth=depth,bound=bound,limit=limit,reverse_depth=reverse_depth),initial=t.state(),inverse=ic,reverse_keys=len(rev),inverse_examples=iw,forward=dict(c),returns=returns,counterexamples=counterexamples,search_closed=closed)

def closure(s,bound=32,limit=500):
    """Unrestricted reachable states, no free-port or pump-free filtering of edges.
    Reject only with evidence, otherwise explicit incomplete status. Exact finite
    active closure includes every legal successor and no capacity-blocked edge.
    """
    t=fresh(s);root=canon(t);states={root:t.state()};parents={root:None};q=deque([root]);c=Counter();graph={};peak=len(t.agents)
    def path(k):
        out=[];ss=[]
        while parents[k] is not None:
            a,p=parents[k];out.append(p);ss.append(states[a]);k=a
        return out[::-1],ss[::-1]
    def result(status,k,w=None):
        ps,_=path(k);return dict(status=status,prefix=ps,terminal=states[k],witness=w,counts=dict(c),states=len(states),peak=peak)
    while q:
        k=q.popleft();u=fresh(states[k]);ps,ss=path(k);c['expanded']+=1
        h=screen(u) or ancestral(u,[(a,ps[i:]) for i,a in enumerate(ss)])
        if h:return result(h['type'],k,h)
        if not u.active_pairs():return result('normal_form',k)
        if c['expanded']>=limit:return result('state_bound',k)
        row=[]
        for p in u.active_pairs():
            v=fork(u);v.rewrite(*p);c['edges']+=1;peak=max(peak,len(v.agents));key=canon(v);row.append(key)
            if key not in states:states[key]=v.state();parents[key]=(k,p);q.append(key)
            if len(v.agents)>bound:
                prefix,ss=path(key);h=screen(v) or ancestral(v,[(a,prefix[i:]) for i,a in enumerate(ss)])
                return result(h['type'] if h else 'population_bound',key,h)
        graph[k]=row
    # exact quotient. Every state active; reverse reachability to root checks recurrence.
    rev={k:[] for k in states}
    for k,ks in graph.items():
        for j in ks:rev[j].append(k)
    back={root};todo=[root]
    while todo:
        for j in rev[todo.pop()]:
            if j not in back:back.add(j);todo.append(j)
    return dict(status='closed_recurrent' if len(back)==len(states) else 'closed_active',counts=dict(c),states=len(states),peak=peak,returnable=len(back),quotient=list(states.values()))

def new_targets(n=48):
    # Preserve exactly a target-side commutation grid through inverse contraction.
    # Sample independent tree-first binary nets then take an actual successor.
    # Accept only initially active, connected, not immediately screened candidates.
    seen=set();total=0
    for size in (6,8,10,12):
        got=0
        for u,meta in generate(size,1000,102000+size):
            if 'epsilon' in u.agents.values() or screen(u):continue
            p=next(p for p in u.active_pairs() if kind(u,p)=={'gamma','delta'})
            v=fork(u);v.rewrite(*p)
            if screen(v) or not connected(v) or not v.active_pairs():continue
            k=canon(v)
            if k in seen:continue
            seen.add(k);got+=1;total+=1
            yield dict(group='screened_grid',n=size,meta=meta,source=u.state(),pair=p,initial=v.state())
            if got>=n//4:break

def inherited_targets():
    for g,s in targets():yield dict(group=g,initial=s)
    for r in candidates():yield dict(group='G101_mutation',initial=r['predecessor'])

def run(mode,lo,hi):
    gen=inherited_targets() if mode=='inherited' else new_targets()
    rows=[]
    for i,r in enumerate(gen):
        if i<lo:continue
        if i>=hi:break
        # Binary inverse grammar only. Epsilon worlds are not in this return search.
        if 'epsilon' in fresh(r['initial']).agents.values():continue
        a=audit(r['initial'],depth=15,bound=24,limit=60,reverse_depth=2 if len(fresh(r['initial']).agents)<=8 else 1)
        b=closure(r['initial'],bound=32,limit=350)
        rows.append(dict(index=i,source=r,search=a,closure=b))
        print(mode,i,r['group'],a['inverse'].get('verified_predecessors'),a['forward'],b['status'],flush=True)
        write(f'g102_{mode}_{lo}_{hi}.json',rows)
if __name__=='__main__':
    import sys
    run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
