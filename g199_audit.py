"""Independent set-based causal replay and six-rule enumeration controls."""
from g199_research import *

def audit_screen(z):
    st=Counter();shared=[];bank=z['branches']
    for idx,r in enumerate(z['rows']):
        u=Universe.from_state(r['initial']);initial=canon(u);birth={a:set() for a in u.agents};rules=[];pos=0;ss={s['step']:s for s in r['splits']};hits=[]
        for end in r['rounds']:
            ps=u.active_pairs();assert [list(p) for p in ps]==r['trace'][pos:end]
            for p in ps:
                cs0=components(u);old=next(c for c in cs0 if p[0] in c);d=birth.pop(p[0])|birth.pop(p[1]);n=u.next_id;rule=u.rewrite(*p);k=R6.index(rule);rules.append(k);before=pos;pos+=1
                for a in range(n,u.next_id):birth[a]=d|{before}
                cs=components(u);delta=len(cs)-len(cs0);expected=[sum(rules[i]==j for i in d) for j in range(6)];assert r['events'][before]==dict(rule=k,cone=expected,delta=delta)
                if delta>0:
                    children=[c for c in cs if c&(old-set(p)|set(range(n,u.next_id)))];s=ss[pos];assert len(children)==2;assert [canon(component(u,c)) for c in children]==[canon(ready(x)) for x in s['children']]
                    for c,b in zip(children,s['branches']):assert canon(component(u,c))==canon(ready(bank[b]['initial']))
                    if any(canon(component(u,c))==initial for c in children):hits.append(pos)
                    statuses=[bank[b]['status'] for b in s['branches']]
                    if 'unresolved' in statuses and any(x in ('renewing','nonempty_normal') for x in statuses):
                        j=statuses.index('unresolved');other=set(children[j]);b=bank[s['branches'][1-j]];w=Universe.from_state(u.state());tr=[];key=canon(component(w,other));_,ids=lift(w,b['screen']['initial'],children[1-j],b['screen']['trace'],tr)
                        if b['recurrence']:
                            c=b['recurrence'];oldids=set(ids);_,ids=lift(w,c['initial'],ids,c['trace'],tr);assert not oldids&ids and canon(component(w,ids))==canon(ready(c['initial']))
                        else:assert not component(w,ids).active_pairs()
                        assert canon(component(w,other))==key;boundary=len(tr);pkey=canon(component(w,ids))
                        for p2 in component(w,other).active_pairs():w.rewrite(*p2);tr.append(list(p2))
                        assert any(c==ids for c in components(w)) and canon(component(w,ids))==pkey
                        shared.append(dict(index=idx,step=pos,initial=u.state(),trace=tr,final=w.state(),persistent_steps=boundary,other_steps=len(tr)-boundary,branch=s['branches'][j],sibling=s['branches'][1-j],A=ready(component(u,other).state()).state(),P=r['initial']))
            st['rounds']+=1
        assert pos==len(r['trace']) and u.state()==r['final'] and hits==r['returns'];st['histories']+=1;st['native_steps']+=pos
    for b in bank:
        z=b['screen'];u=Universe.from_state(z['initial']);p=0
        for _ in range(z['rounds']):
            ps=u.active_pairs();assert [list(x) for x in ps]==z['trace'][p:p+len(ps)]
            for x in ps:u.rewrite(*x);p+=1
        assert p==len(z['trace']) and u.state()==z['final'];st['branch_steps']+=p
        if b['status']=='extinct':assert not u.agents
        if b['status']=='nonempty_normal':assert u.agents and not u.active_pairs()
        if b['status']=='renewing':
            c=b['recurrence'];v=Universe.from_state(c['initial']);old=set(v.agents);p=0
            for end in c['rounds']:
                assert [list(x) for x in v.active_pairs()]==c['trace'][p:end]
                for x in c['trace'][p:end]:v.rewrite(*x);assert len(components(v))==1
                p=end
            assert p==len(c['trace']) and v.state()==c['final'] and not old&set(v.agents) and canon(v)==canon(u);st['recurrence_steps']+=p
    st['branches']=len(bank);st['shared']=len(shared);st['shared_steps']=sum(len(x['trace']) for x in shared)
    return dict(stats=dict(st),shared=shared)

def audit_frontier6(f):
    reg={};r=Tagged(Universe.from_state(f['initial']),reg);ev=[tuple(e) for e in f['events']];idx={e:i for i,e in enumerate(ev)};assert len(idx)==len(ev);rules=[]
    for i,p in enumerate(f['trace']):
        k=R6.index(rule_name(r.u,p));rules.append(k);assert r.step(tuple(p))==ev[i]
    assert r.u.state()==f['final'];assert [sum(1<<i for i,k in enumerate(rules) if k==j) for j in range(6)]==[int(x,16) for x in f['rule_masks']]
    s=Tagged(Universe.from_state(f['initial']),reg);birth={tag:set() for tag in s.tags.values()};pos=0;q=f['quota']
    def cone(p):
        e=s.event(p);d=birth[e[0]]|birth[e[1]];c=[sum(rules[i]==j for i in d) for j in range(6)];c[R6.index(rule_name(s.u,p))]+=1;return e,d,c
    for end in f['rounds']:
        assert {cone(p)[0] for p in s.u.active_pairs() if fits(cone(p)[2],q)}==set(ev[pos:end])
        for e in reversed(ev[pos:end]):
            inv={t:a for a,t in s.tags.items()};p=tuple(sorted(inv[t] for t in e));ee,d,c=cone(p);i=idx[e];assert p in s.u.active_pairs() and ee==e and sum(1<<j for j in d)==int(f['deps'][i],16) and fits(c,q)
            n=s.u.next_id;s.step_event(e)
            for a in range(n,s.u.next_id):birth[s.tags[a]]=d|{i}
        pos=end
    assert pos==len(ev) and s.tagged_state()==r.tagged_state()
    b=sorted((cone(p)[0],tuple(cone(p)[2]),fits(cone(p)[2],q)) for p in s.u.active_pairs());assert b==sorted((tuple(x['event']),tuple(x['counts']),x['eligible']) for x in f['blocked'])
    if f['status']=='saturated':assert not any(x['eligible'] for x in f['blocked'])
    return len(ev)*2

def rule_name(u,p):
    s={u.agents[a] for a in p}
    if len(s)==1:return next(iter(s))+'-'+next(iter(s))
    return 'gamma-delta' if s=={'gamma','delta'} else 'gamma-epsilon' if 'gamma' in s else 'delta-epsilon'

def brute6(A,T,L):
    target=canon(T);q=deque([(A.state(),(0,)*6)]);seen={(canon(A),(0,)*6)};hits=set();trials=0
    while q:
        s,c=q.popleft();u=Universe.from_state(s)
        if canon(u)==target:hits.add(c)
        if sum(c)==L:continue
        for p in u.active_pairs():
            v=Universe.from_state(s);k=R6.index(v.rewrite(*p));trials+=1;cc=list(c);cc[k]+=1;cc=tuple(cc);key=(canon(v),cc)
            if key not in seen:seen.add(key);q.append((v.state(),cc))
    return hits,trials,len(seen)

def controls(z):
    rng=random.Random(199004);out=[];inputs=[]
    # Targets obtained by actual native rewrites of sampled matched architectures;
    # negative controls use a different reachable target or a foreign phase.
    for i in range(0,192,8):
        r=z['rows'][i+(i//8)%2];A=ready(r['initial']);v=ready(A.state());L=4
        for _ in range(L):
            ps=v.active_pairs()
            if not ps:break
            v.rewrite(*rng.choice(ps))
        inputs.append((A,v,L));inputs.append((A,ready(phase_roots()[0][2]),3))
    # Explicit epsilon-mediated split and repair controls from the inherited bank.
    zz=read('g191_evidence.json')
    for r in zz['controls']:
        if r['rule'] not in ('gamma-epsilon','delta-epsilon'):continue
        A=ready(r['initial']);v=ready(A.state());L=min(4,len(r['trace']))
        for p in r['trace'][:L]:v.rewrite(*p)
        inputs.append((A,v,L))
    for A,T,L in inputs:
        h,tr,n=brute6(A,T,L);rs=solve6(A,T,L,3000,3000,3000);got=set();steps=0
        for r in rs:
            f=r['frontier'];steps+=audit_frontier6(f);assert r['status']!='capped'
            if r['status']=='hit':
                got.add(tuple(f['quota']));v=Universe.from_state(f['initial'])
                for p in r['cut']['hit']['trace']:v.rewrite(*p)
                assert canon(v)==canon(T)
        assert got==h,(got,h)
        out.append(dict(initial=A.state(),target=T.state(),depth=L,quota_cases=len(rs),hits=sorted(h),brute_trials=tr,brute_states=n,replay_steps=steps))
    return out

if __name__=='__main__':
    z=read('g199_screen.json');a=audit_screen(z);print('screen audit',a['stats'],flush=True);a['controls']=controls(z);print('controls',len(a['controls']),sum(x['quota_cases'] for x in a['controls']),sum(len(x['hits']) for x in a['controls']),sum(x['brute_trials'] for x in a['controls']),flush=True);open('g199_audit.json','w').write(json.dumps(a,separators=(',',':'))+'\n')
