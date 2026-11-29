"""Physical donor verification and phase reconvergence certificate."""
from g161_search import *

def physical(q,w,d,c,targets,cap):
    # independent actual graft with fixed donor identifiers; do not use
    # symbolic mark transport or correction in the physical search.
    e,f=targets[0];u,_,O,D=lift(q,d,w,e,f);miss=[e for e in wires(D) if u.wires[e[0]]!=e[1]];assert len(miss)==1;x,y=miss[0][::-1] if f else miss[0];assert (cls(u,x),cls(u,y))==c
    stats=collections.Counter();seen=set();cost=phi(d);start=phi(u);M=(cost+len(d.agents)//2)//2;G=(M-sum(x=='gamma' for x in d.agents.values()))//2;A=(M-sum(x=='delta' for x in d.agents.values()))//2;budgets=((M,G,A,0),(M+2,G+1,A+1,1));maxlen=cost+4
    def colored(v):
        # exact rooted port code with fixed donor IDs, including detached comps
        def code(a):
            k,order=rooted(v,a);return tuple((r, a if a in O else 0) for a,r in zip(order,k))
        return tuple(sorted(code(min(g&O)) if g&O else min(code(a) for a in g) for g in components(v)))
    def dfs(v,m,g,a,defect,L):
        if stats['states']>=cap:stats['capped_branches']+=1;return
        closed=v.wires[x]==y
        if not closed:
            mark=(v.wires[x],v.wires[y]);assert not any(a in O for a,i in mark)
            if any(i==0 for z,i in mark):stats['principal_lock']+=1;return
            if defect==1 and not(v.agents[mark[0][0]]==v.agents[mark[1][0]] and c[0]==c[1]==1-cls(v,mark[0])==1-cls(v,mark[1])):stats['unclosable']+=1;return
        k=(m,g,a,defect,colored(v))
        if k in seen:stats['memo_hits']+=1;return
        seen.add(k);stats['states']+=1
        if (m,g,a,defect) in budgets:
            stats[f'ledger_{L}']+=1
            if closed:
                stats[f'closed_{L}']+=1;assert phi(v)-start==cost;assert set(O) in components(v)
                r=sub(v,set(v.agents)-O)
                for e,f in targets:
                    P,*_=lift(q,d,w,e,f);assert mapping(P,r) is None
            if L==maxlen:return
        for p in v.active_pairs():
            if set(p)&O:continue
            s,t=[v.agents[z] for z in p];mix=s!=t;nm=m+int(mix);ng=g+int(s==t=='gamma');na=a+int(s==t=='delta')
            if nm>M+2 or ng>G+1 or na>A+1:continue
            if mix and any(v.wires[z,i][0] in O for z in p for i in (1,2)):stats['strand_rejected']+=1;continue
            wv=clone(v);wv.rewrite(*p);stats['native_trials']+=1;gain=phi(wv)-phi(v);nd=defect+(1-gain)//4;assert gain in (1,-3,-7)
            if nd>1:stats['defect_rejected']+=1;continue
            if not closed and wv.wires[x]==y:stats['closures']+=1
            stats['admitted_steps']+=1;dfs(wv,nm,ng,na,nd,L+1)
    dfs(u,0,0,0,0,0);return dict(stats)

def local_audit():
    counts=collections.Counter();hist=collections.Counter()
    for rule,u in fixtures():
        # fixture exterior ports have other free ports, use actual wire H counts
        def hs(v):return [sum(cls(v,a)==cls(v,b)==i for a,b in wires(v)) for i in (0,1)]
        H=hs(u);before=set(wires(u));p=potential3(u);u.rewrite(1,2);gain=(potential3(u)-p)//3;k=(1-gain)//4;after=hs(u);delta=[b-a for a,b in zip(H,after)];new=set(wires(u))-before
        if rule=='gamma-delta':assert delta==[0,0]
        else:
            assert delta==[int(rule=='delta-delta')-k,int(rule=='gamma-gamma')-k]
            cross=sum(cls(u,a)!=cls(u,b) for a,b in new);assert cross<=k
            hist[(rule,k,cross)]+=1
        counts['fixtures']+=1
    return dict(counts),[[*k,v] for k,v in sorted(hist.items())]

def phase_certificate():
    # Standard-library event identity observer, based on the actual inherited
    # reference trace (avoid inherited optional imports).
    r=load('g136_cores.json')['rows'][2];w=r['core'];u=clone(w['initial']);template=clone(u);mp={int(a):b for a,b in w['mapping'].items()};ids={a:a for a in u.agents};tok={a:('initial',a) for a in u.agents};birth=[];ev={}
    for p in w['trace']:
        n=template.next_id;template.rewrite(*p);birth.append(list(range(n,template.next_id)))
    for k in range(16):
        for j,p in enumerate(w['trace']):
            x,y=sorted(ids[a] for a in p);ev[k,j]=frozenset((tok[x],tok[y]));n=u.next_id;u.rewrite(x,y);del tok[x],tok[y]
            for i,a in enumerate(birth[j]):ids[a]=n+i;tok[n+i]=('birth',k,j,i)
        ids={a:ids[b] for a,b in mp.items()}
    lookup={p:e for e,p in ev.items()};u=clone(w['initial']);tok={a:('initial',a) for a in u.agents};done=set();trace=[]
    def step(p,e):
        assert frozenset(tok[x] for x in p)==ev[e] and e not in done;n=u.next_id;u.rewrite(*p)
        for a in p:del tok[a]
        for i,a in enumerate(range(n,u.next_id)):tok[a]=('birth',*e,i)
        done.add(e);trace.append(list(p))
    def active():return {frozenset(tok[x] for x in p):p for p in u.active_pairs()}
    for k,j in r['min_sequence']:step(active()[ev[k,j]],(k,j))
    assert u.agents==clone(r['min_state']).agents and u.wires==clone(r['min_state']).wires;min_length=len(trace)
    z=load('g161_phase.json')['min_witness'];phase_trace=z['trace']
    for p in phase_trace:step(tuple(p),lookup[frozenset(tok[a] for a in p)])
    assert u.agents==clone(z['state']).agents and u.wires==clone(z['state']).wires;phase=u.state();phase_end=len(trace);K=max(e[0] for e in done)+1
    for e,p in ev.items():
        if e[0]>=K:break
        if e not in done:step(active()[p],e)
    assert mapping(clone(w['initial']),u);assert len(done)==K*len(w['trace'])
    return dict(root=w['initial'],trace=trace,min_length=min_length,phase_end=phase_end,phase=phase,return_state=u.state(),return_periods=K,phi=phi(clone(phase)),completion_length=len(trace)-phase_end)

def run():
    d=clone(load('g136_cores.json')['rows'][2]['min_state']);z=load('g161_search.json');tc=target_classes(d);rng=random.Random(161900);closed=[r for r in z['rows'] if r['stats'].get('closures') and r['complete']];other=[r for r in z['rows'] if r['complete'] and r['stats']['states']>1];cases=rng.sample(closed,min(80,len(closed)))+rng.sample(other,80);tot=collections.Counter();rows=[]
    for r in cases:
        q=clone(r['root']);w=tuple(map(tuple,r['mark']));c=tuple(r['classes']);s=physical(q,w,d,c,tc[c],1000);assert not s.get('capped_branches');assert all(s.get(k,0)==r['stats'].get(k,0) for k in ('ledger_18','ledger_22','closed_18','closed_22','closures')),(s,r['stats']);tot.update(s);rows.append(dict(root=r['root'],mark=r['mark'],classes=c,stats=s))
    a,h=local_audit();return dict(physical=dict(tot),cases=rows,local=a,hist=h,phase=phase_certificate())
if __name__=='__main__':
    z=run();save('g161_verify.json',z);print(z['physical'],z['local'],{k:v for k,v in z['phase'].items() if k not in ('root','trace','phase','return_state')})
