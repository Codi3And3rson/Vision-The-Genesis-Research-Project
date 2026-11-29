"""Independent profile replay, branch-local classification and arithmetic audit."""
from g196_research import *
from g189_waste import extinction

def audit_balance():
    # Independently enumerate rule-count triples, with no inventory/order assumptions.
    # Cap 18 is sufficient for all differences in [-4,4] and quotas <=7.
    table={}
    for m,g,d in product(range(19),repeat=3):
        L=m+g+d
        if L>18:continue
        v=(m-2*g,m-2*d)
        for quota in range(min(g+d,7)+1):
            k=(*v,quota);table[k]=min(L,table.get(k,INF))
    st=Counter()
    for dg,dd in product(range(-4,5),repeat=2):
        for q in range(8):
            a=(6,6,0);b=(6+dg,6+dd,0);v=balance(a,b,splits=q);expected=table.get((dg,dd,q),INF)
            assert (v if v<=18 else INF)==expected,(dg,dd,q,v,expected);st['comparisons']+=1
            if expected!=INF:st['reachable_relaxation']+=1
    return dict(st)

def audit_profiles(z):
    st=Counter();bank={};occ=[]
    for i,r in enumerate(z['rows']):
        u=Universe.from_state(r['initial']);pos=0;events={e['step']:e for e in r['events']};seen_events=[]
        for row in r['rounds']:
            ps=u.active_pairs();assert [list(p) for p in ps]==r['trace'][pos:pos+len(ps)];before=species(u);rules=Counter();ann=Counter()
            for p in ps:
                n=len(components(u));rule=u.rewrite(*p);pos+=1;rules[rule]+=1;cs=components(u);delta=len(cs)-n
                if rule in ANN:ann['split' if delta>0 else 'extinct' if delta<0 else 'connected']+=1
                if delta:
                    e=events[pos];assert e['change']==delta and e['rule']==rule and e['sizes']==sorted(map(len,cs)) and e['species']==json.loads(json.dumps(sorted(species(component(u,c)) for c in cs)));seen_events.append(pos)
                    if delta>0:
                        assert n==1 and len(cs)==2
                        # New siblings of this event only: unaffected components are excluded
                        # by matching surviving IDs from pre-rewrite components is unnecessary
                        # here because the 25 events occur in a single-component trunk.
                        keys=[]
                        for ids in cs:
                            v=ready(component(u,ids).state());k=canon(v)
                            if k not in bank:
                                idx=len(bank);tr=extinction(v,12);c=None;screen=None
                                if tr is not None:status='extinct'
                                else:
                                    screen=scan(v,rounds=16,popcap=128)
                                    if screen['status']=='normal' and screen['final']['agents']:status='nonempty_normal'
                                    elif screen['status']=='cycle' and len(components(ready(screen['final'])))==1:
                                        c=lineage_cert(screen['final']);status='renewing' if c else 'unresolved_cycle'
                                    else:status='unresolved'
                                bank[k]=dict(index=idx,initial=v.state(),status=status,extinction=tr,screen=screen,recurrence=c)
                            keys.append(bank[k]['index'])
                        occ.append(dict(profile=i,step=pos,branches=keys))
            assert dict(Counter('-'.join(sorted((u.agents[a],u.agents[b]))) for a,b in u.active_pairs()))==row['active']
            assert dict(rules)==row['counts'] and dict(ann)==row['ann'] and list(species(u))==row['species'] and sorted(map(len,components(u)))==row['components']
            assert balance(before,species(u),ann['split'],0,ann['connected']+ann['extinct'])<=len(ps)
        assert pos==len(r['trace']) and u.state()==r['final'] and sorted(seen_events)==sorted(events)
        st['profiles']+=1;st['interactions']+=pos;st['rounds']+=len(r['rounds'])
    rows=list(bank.values());st['branch_occurrences']=sum(len(o['branches']) for o in occ);st['distinct_branches']=len(rows)
    st.update(Counter('branch_'+r['status'] for r in rows))
    # Replay branch results and the round-fair recurrence where available.
    for r in rows:
        if r['extinction'] is not None:
            u=ready(r['initial'])
            for p in r['extinction']:u.rewrite(*p);st['branch_replay_steps']+=1
            assert not u.agents
        if r['screen'] is not None:
            u=replay_screen(r['screen']);st['branch_replay_steps']+=len(r['screen']['trace'])
        if r['recurrence']:
            c=r['recurrence'];v=Universe.from_state(c['initial']);root=canon(v);old=set(v.agents);p0=0
            for end in c['rounds']:
                assert [list(p) for p in v.active_pairs()]==c['trace'][p0:end]
                for p in c['trace'][p0:end]:v.rewrite(*p);assert len(components(v))==1;st['branch_replay_steps']+=1
                p0=end
            assert v.state()==c['final'] and canon(v)==root and not old&set(v.agents)
    return dict(stats=dict(st),branches=rows,occurrences=occ)

def shared_continuation(profiles,audit):
    rows=[]
    for o in audit['occurrences']:
        profile=profiles['rows'][o['profile']];v=Universe.from_state(profile['initial'])
        for p in profile['trace'][:o['step']]:v.rewrite(*p)
        cs=components(v);assert len(cs)==2
        for j,idx in enumerate(o['branches']):
            b=audit['branches'][idx]
            if b['status'] not in ('renewing','nonempty_normal'):continue
            start=v.state();t=[];other=set(cs[1-j]);old=set(cs[j]);other_key=canon(component(v,other))
            u,current=lift(v,b['screen']['initial'],cs[j],b['screen']['trace'],t)
            assert canon(component(v,other))==other_key and canon(component(v,current))==canon(u)
            if b['recurrence']:
                c=b['recurrence'];before=set(current)
                _,current=lift(v,c['initial'],current,c['trace'],t)
                assert not before&current and canon(component(v,current))==canon(ready(c['initial']))
            else:assert not component(v,current).active_pairs()
            key=canon(component(v,current));boundary=len(t);ps=[p for p in v.active_pairs() if set(p)<=other]
            for p in ps:v.rewrite(*p);t.append(list(p))
            assert set(current)<=set(v.agents) and canon(component(v,current))==key and any(set(current)==ids for ids in components(v))
            rows.append(dict(profile=o['profile'],step=o['step'],branch=idx,initial=start,trace=t,final=v.state(),persistent_steps=boundary,other_steps=len(ps),status=b['status']))
    return rows

if __name__=='__main__':
    z=audit_profiles(read('g196_profiles.json'));z['balance']=audit_balance();z['shared']=shared_continuation(read('g196_profiles.json'),z);print(z['stats'],z['balance'],flush=True);open('g196_audit.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
