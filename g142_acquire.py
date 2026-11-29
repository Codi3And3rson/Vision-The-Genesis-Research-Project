"""Present-only motif acquisition, followed by independently labelled future outcomes."""
import itertools,json,random
from collections import Counter,defaultdict
from g135_identity import State,prepared,clone
from g135_mutants import correspondence
from g140_fingerprint import template,rotations
from g134_demo import mapped
from g141_match import build
from g138_signals import delayed
from g136_cores import components

def extend(w,n=4):
    start=clone(w['initial']);u=clone(start);_,tr,_,births,_,mp=template(w);m={a:a for a in start.agents};seq=[]
    for _ in range(n):
        for q,bs in zip(tr,births):
            p=tuple(sorted(m[a] for a in q));seq.append(p);k=u.next_id;u.rewrite(*p);m.update(zip(bs,range(k,u.next_id)))
        m={a:m[b] for a,b in mp.items()};assert mapped(start,u,m)
    return dict(initial=start.state(),trace=seq,mapping=m)

def acquire(u):
    # No trace, event identities, parent ID or future information enters this function.
    stars=[]
    for a,s in u.agents.items():
        if s!='delta':continue
        ep=[u.wires.get((a,i)) for i in range(3)]
        if None in ep or len({x for x,i in ep})!=3 or any(x==a for x,i in ep):continue
        sig=tuple((u.agents[x],i) for x,i in ep)
        if sig[0]!=('delta',1):continue
        stars.append((sig,a,frozenset(x for x,i in ep)))
    for xs in itertools.combinations(stars,4):
        xs=sorted(xs);sig=tuple(x[0] for x in xs);aa=tuple(x[1] for x in xs);ne=set().union(*(x[2] for x in xs))
        if len(set(sig))!=4 or len(ne)!=12 or ne.intersection(aa):continue
        yield sig,aa

def outcomes(w):
    # Future accessed only AFTER the present-only candidate rule is fixed.
    u=clone(w['initial']);live=set(u.agents);death={};kinds=[]
    for k,p in enumerate(w['trace']):
        p=tuple(p);s,t=[u.agents[a] for a in p];kind=s if s==t else 'mixed';kinds.append(kind)
        for a in p:
            if a in live:death[a]=(k,kind,next(b for b in p if b!=a))
        u.rewrite(*p)
        if len(death)==len(live):break
    assert len(death)==len(live)
    return death

def classify(aa,death):
    if any(death[a][1]!='delta' for a in aa):return 'mixed',None
    if any(death[a][2] not in aa for a in aa):return 'outside',None
    pairs=tuple(sorted({tuple(sorted((i,aa.index(death[a][2])))) for i,a in enumerate(aa)}));assert len(pairs)==2
    return ''.join(str(i) for p in pairs for i in p),sorted({death[a][0] for a in aa})

def frontier(w,rng,steps):
    ev,lookup=prepared(dict(witness=w,initial_population=len(w['initial']['agents'])),32);x=State(w['initial']);prefix=[]
    for _ in range(steps):
        opts=x.active();t=rng.choice(list(opts));e=lookup[t];x.step(opts[t],e);prefix.append(e)
    st=clone(x.u);K=max([e[0] for e in prefix]+[lookup[t][0] for t in x.active()])+1;tr=[]
    def execute(e):
        q=x.active()[frozenset(ev[e])];tr.append(q);x.step(q,e)
    for e in ev:
        if e[0]>=K:break
        if e not in x.done:execute(e)
    for k,j in prefix:execute((k+K,j))
    m=correspondence(st,x.u);assert mapped(st,x.u,m)
    return dict(initial=st.state(),trace=tr,mapping=m)

def scan():
    cores={r['id']:r for r in json.load(open('g136_cores.json'))['rows']};rng=random.Random(142001);sources={};stats=defaultdict(Counter);groups=defaultdict(lambda:defaultdict(lambda:defaultdict(Counter)));examples={};coverage=defaultdict(set);fixed=tuple(sorted(tuple(tuple(x[:2]) for x in g) for g in [json.load(open('g141_match.json'))['matched'][0]['signature'][i:i+3] for i in range(0,12,3)]))
    fixedrows=[];records=[]
    def visit(pid,split,key,w):
        u=clone(w['initial']);cands=list(acquire(u));
        if cands:
            try: death=outcomes(w);ww=w
            except AssertionError: ww=extend(w);death=outcomes(ww)
            sources[key]=ww
        stats[split,pid]['frontiers']+=1;stats[split,pid]['candidates']+=len(cands);hist=Counter();f=[]
        for sig,aa in cands:
            code,ks=classify(aa,death);hist[code]+=1;groups[sig][split][pid][code]+=1;coverage[sig,split,pid].add(key);examples.setdefault((sig,split,pid,code),(key,aa,ks))
            if sig==fixed:f.append(dict(order=aa,outcome=code,phases=ks))
        stats[split,pid].update(hist);stats[split,pid]['frontiers_with_candidate']+=bool(cands);stats[split,pid]['fixed_frontiers']+=bool(f);stats[split,pid]['fixed_candidates']+=len(f)
        if f:fixedrows.append(dict(parent=pid,split=split,key=key,rows=f))
        records.append(dict(parent=pid,split=split,key=key,population=len(u.agents),hist=dict(hist),fixed=len(f)))
    for pid,r in cores.items():
        for j,w,_ in rotations(r['core']):visit(pid,'train',f'{pid}:rot:{j}',w)
    # G141 already explored these roots; all constituent phases are discovery data.
    for r in json.load(open('g140_reorder.json'))['rows']:
        for j,w,_ in rotations(r['witness']):
            visit(r['parent'],'train',f"{r['parent']}:old:{r['trial']}:{j}",w)
    print('train complete',len(sources),len(groups),flush=True)
    # Freeze discovery rules before inspecting fresh frontiers.
    pairs=[];good={'0123','0213','0312'}
    for sig,g in groups.items():
        for a,b in itertools.combinations(g['train'],2):
            x,y=g['train'][a],g['train'][b]
            if len(x)==len(y)==1 and set(x)<=good and set(y)<=good and set(x)!=set(y):
                pairs.append((sig,a,b,next(iter(x)),next(iter(y)),len(coverage[sig,'train',a]),len(coverage[sig,'train',b])))
    pairs.sort(key=lambda x:(-min(x[-2:]),-sum(x[-2:]),x));print('frozen rules',len(pairs),flush=True)
    for pid,r in cores.items():
        for i in range(32):
            w=frontier(r['core'],rng,12+3*i);visit(pid,'holdout',f'{pid}:new:{i}',w)
        print('holdout',pid,flush=True)
    rules=[];realized=[];choice=json.load(open('g137_selector.json'))['rows'][1]
    for sig,a,b,ca,cb,na,nb in pairs:
        g=groups[sig];ha=g['holdout'].get(a,{});hb=g['holdout'].get(b,{});status='confirmed' if set(ha)=={ca} and set(hb)=={cb} else 'contradicted' if set(ha)-{ca} or set(hb)-{cb} else 'unobserved'
        row=dict(signature=sig,parents=[a,b],predicted=[ca,cb],train=[dict(g['train'][a]),dict(g['train'][b])],train_frontiers=[na,nb],holdout=[dict(ha),dict(hb)],holdout_frontiers=[len(coverage[sig,'holdout',a]),len(coverage[sig,'holdout',b])],status=status);rules.append(row)
    # Realize fixed-rule positive cases, and training-frozen rules confirmed on new roots.
    jobs=[]
    for i,r in enumerate(rules):
        if r['status']=='confirmed':jobs.append((i,r))
    for i,r in enumerate(rules):
        if r['status']=='unobserved' and min(r['train_frontiers'])>=2:jobs.append((i,r))
    print('rules summary',Counter(r['status'] for r in rules),'jobs',len(jobs),flush=True)
    for i,r in jobs[:8]:
        sig=tuple(tuple(tuple(x) for x in s) for s in r['signature']);a,b=r['parents'];ca,cb=r['predicted'];ma=[tuple(map(int,ca[j:j+2])) for j in (0,2)];mb=[tuple(map(int,cb[j:j+2])) for j in (0,2)];ass=next(x for x in itertools.permutations(range(4)) if {frozenset(x[j] for j in p) for p in ma}=={frozenset((0,2)),frozenset((1,3))} and {frozenset(x[j] for j in p) for p in mb}=={frozenset((0,3)),frozenset((1,2))})
        for pid,code in zip((a,b),(ca,cb)):
            split='holdout' if (sig,'holdout',pid,code) in examples else 'train';key,aa,ks=examples[sig,split,pid,code];w=sources[key]
            try:
                rr=build(cores[pid],w,(key,0,aa,ks),choice,ass)
            except (AssertionError,ValueError,KeyError) as e:
                print('build fail',i,pid,key,repr(e),flush=True);continue
            rr.update(rule=i,split=split,acquisition_key=key,signature=sig);rr['trials']=[delayed(rr,rng,d,128) for d in (0,32,128)];realized.append(rr);print('native',i,pid,split,rr['daughter_ceiling'],flush=True)
    return dict(fixed_signature=fixed,fixed_rows=fixedrows,stats=[dict(split=s,parent=p,**v) for (s,p),v in stats.items()],frontiers=records,distinct_signatures=len(groups),rules=rules,realized=realized)
if __name__=='__main__':
    z=scan();json.dump(z,open('g142_acquire.json','w'),indent=2);print(z['stats'],flush=True)
