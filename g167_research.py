"""Native component genealogy and bounded expanding-recurrence screen."""
from g166_research import *
from g155_search import mutate

def parts(u,ids):
    unseen=set(ids);out=[]
    while unseen:
        a=min(unseen);unseen.remove(a);todo=[a];p={a}
        while todo:
            a=todo.pop()
            for i in range(3):
                b=u.wires[a,i][0]
                if b in unseen:unseen.remove(b);p.add(b);todo.append(b)
        out.append(p)
    return out

def scan(root,rounds=30,pop_cap=256,event_cap=1000,canon_cap=64):
    u=clone(root);u.capacity=10000;u.fuel=1000000
    assert len(u.wires)==3*len(u.agents) and len(parts(u,u.agents))==1 and set(u.agents.values())<={'gamma','delta'}
    live={():set(u.agents)};owner={a:() for a in u.agents};hist=[];events=[];splits=[];extinct=[];memo={():{}};matches=[];seen=set();checks=0;stop='round_limit'
    for r in range(rounds+1):
        assert {frozenset(s) for s in live.values()}=={frozenset(s) for s in parts(u,u.agents)}
        ps=u.active_pairs();active={owner[a] for a,b in ps};assert all(owner[a]==owner[b] for a,b in ps)
        hist.append(dict(round=r,events=len(events),population=len(u.agents),components=len(live),active=len(active),sizes=sorted(map(len,live.values())),active_sizes=sorted(len(live[p]) for p in active)))
        for p,ids in sorted(live.items()):
            if len(ids)>canon_cap or p not in active:continue
            v=sub(u,ids);k=canon(v);checks+=1;old=memo[p].get(k)
            if old is not None and old['path']!=p:
                parent=old['path'];others=[q for q in live if q[:len(parent)]==parent and q!=p]
                if others and not any(m['path']==list(p) and m['start_event']==old['event'] for m in matches):
                    a=clone(old['state']);w=clone(a);w.capacity=10000;w.fuel=1000000;mp={x:x for x in a.agents};tr=[]
                    for e in events[old['event']:]:
                        if tuple(e['path'])[:len(parent)]!=parent:continue
                        q=tuple(mp[x] for x in e['pair']);n=w.next_id;w.rewrite(*q);tr.append(q)
                        for x in e['pair']:del mp[x]
                        mp.update(zip(e['born'],range(n,w.next_id)))
                    F={mp[x] for x in ids};assert F in parts(w,w.agents) and mapping(a,sub(w,F)) and len(w.agents)>len(a.agents)
                    matches.append(dict(path=list(p),start_event=old['event'],end_event=len(events),root=a.state(),trace=tr,final=w.state(),parent_ids=sorted(F),other_active=sum(q in active for q in others)))
            if old is None:memo[p][k]=dict(path=p,event=len(events),state=v.state())
        if not ps:stop='normal';break
        if all(len(s)<=canon_cap for s in live.values()):
            key=canon(u)
            if key in seen:stop='cycle';break
            seen.add(key)
        if r==rounds:break
        if len(u.agents)+2*sum(u.agents[a]!=u.agents[b] for a,b in ps)>pop_cap:stop='population_cap';break
        if len(events)+len(ps)>event_cap:stop='event_cap';break
        for a,b in ps:
            p=owner[a];assert owner[b]==p;ids=live[p];n=u.next_id;rule=u.rewrite(a,b);born=list(range(n,u.next_id));del owner[a],owner[b];ids.difference_update((a,b));ids.update(born);owner.update({x:p for x in born})
            events.append(dict(pair=[a,b],born=born,path=list(p),round=r+1,rule=rule))
            if rule=='gamma-delta':continue
            cs=parts(u,ids);assert len(cs)<=2
            if len(cs)==2:
                splits.append(dict(event=len(events),round=r+1,path=list(p),sizes=[len(x) for x in cs],rule=rule));del live[p];h=memo.pop(p)
                for i,s in enumerate(cs):
                    q=p+(i,);live[q]=s;memo[q]=h.copy();owner.update({x:q for x in s})
            elif not cs:
                extinct.append(dict(event=len(events),round=r+1,path=list(p)));del live[p];del memo[p]
    assert len(live)==1+len(splits)-len(extinct)
    bound=lambda f:max((h['round']//max(1,f(h)),h['round']) for h in hist)
    return dict(root=root.state(),hist=hist,events=events,splits=splits,extinct=extinct,matches=matches,final=u.state(),stop=stop,topology_checks=checks,active_population_bound=bound(lambda h:min(h['active'],(h['population']-2)//12+1)),active_bound=bound(lambda h:h['active']),component_bound=bound(lambda h:h['components']),settings=[rounds,pop_cap,event_cap,canon_cap])

def control(n):
    states,_=phase_states();D=clone(states[31]);assert len(D.agents)==14
    u=clone(D);u.capacity=10000;u.fuel=1000000;guards=[]
    for _ in range(n-1):
        v,groups=product(u,D);a,b=groups;mp=dict(zip(sorted(u.agents),sorted(a)));guards=[tuple(mp[x] for x in p) for p in guards];blocked={z for p in guards for z in p}
        e=next(w for w in wires(v) if {x[0] for x in w}<=a and all(x[1]>0 and x[0] not in blocked for x in w))
        f=next(w for w in wires(v) if {x[0] for x in w}<=b and all(x[1]>0 for x in w))
        u,p=inverse_ann(v,'delta',e,f);guards.append(p)
    root=clone(u);t=[]
    for p in reversed(guards):u.rewrite(*p);t.append(p)
    cs=parts(u,u.agents);assert len(cs)==n and all(mapping(D,sub(u,s)) for s in cs)
    return root,dict(trace=t,final=u.state(),daughter_count=n)

def run():
    rng=random.Random(167001);rows=[];seen=set();proposed=collections.Counter();skips=collections.Counter()
    def add(label,root,settings):
        proposed[label.split(':')[0]]+=1
        if set(root.agents.values())-{'gamma','delta'} or len(root.wires)!=3*len(root.agents) or len(parts(root,root.agents))!=1 or not root.active_pairs():skips['ineligible']+=1;return
        k=canon(root)
        if k in seen:skips['duplicate']+=1;return
        seen.add(k);z=scan(root,*settings);z['label']=label;rows.append(z)
        if z['splits'] or z['matches']:print(label,z['stop'],len(z['events']),len(z['splits']),max(h['active'] for h in z['hist']),len(z['matches']),flush=True)
    for i,r in enumerate(load('g164_controls.json')['rows']):add(f'active:{i}',clone(r['root']),(30,512,1500,64))
    for i,r in enumerate(load('g163_controls.json')['rows']):add(f'mixed:{i}',clone(r['root']),(25,384,1200,64))
    for i,r in enumerate(load('g155_birth.json')['rows']):add(f'fission:{i}',clone(r['root']),(25,256,1000,64))
    for i,r in enumerate(load('g155_search.json')['witnesses']):
        if r.get('split_only'):add(f'prior_split:{i}',clone(r['root']),(25,192,600,48))
    for n in (4,6,8,10,12,16):
        for i in range(12):add(f'random:{n}:{i}',random_root(rng,n),(25,192,600,48))
    for i,r in enumerate(load('g164_controls.json')['rows']):add(f'mutated:{i}',mutate(rng,clone(r['root'])),(20,256,800,64))
    controls=[]
    for n in (2,3,4,5):
        root,c=control(n);z=scan(root,12,512,2000,80);z['control']=c;controls.append(z);print('calibration',n,len(z['splits']),z['hist'][-1],flush=True)
    save('g167_screen.json',dict(rows=rows,controls=controls,proposed=dict(proposed),skips=dict(skips)))
    print('done',len(rows),sum(len(z['events']) for z in rows),sum(len(z['splits']) for z in rows),sum(len(z['matches']) for z in rows),flush=True)
if __name__=='__main__':run()
