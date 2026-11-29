"""Native branch-local continuations with event-boundary ancestry checks."""
from g167_research import *
CAP=80

def local(u,ids):
    ids=set(ids);v=Universe(capacity=10000,fuel=1000000)
    v.agents={a:u.agents[a] for a in ids};v.wires={(a,i):u.wires[a,i] for a in ids for i in range(3)}
    v.next_id=u.next_id;v.tick=u.tick;v.validate();return v

def certified():
    z={canon(clone(s)) for s in phase_states()[0]}
    for r in load('g166_waves.json')['rows']:
        if r['label'].startswith('phase_'):z.add(canon(clone(r['final'])))
    return z

class Observer:
    def __init__(self,known):
        self.known=known;self.stats=collections.Counter();self.matches=[];self.hits=[]
    def inspect(self,u,path,hist,where):
        if len(u.agents)>CAP:self.stats['over_canonical_cap']+=1;return
        self.stats['exact_checks']+=1;k=canon(u)
        if k in self.known and path not in {tuple(x['path']) for x in self.hits}:
            self.hits.append(dict(path=path,where=where,state=u.state()))
        if k in hist and hist[k][0]!=path:
            self.matches.append(dict(path=path,where=where,ancestor=hist[k],state=u.state()))
        if k not in hist:hist[k]=(path,where,u.state())

def prefix(r,ob):
    u=clone(r['root']);u.capacity=10000;u.fuel=1000000
    live={():set(u.agents)};owner={a:() for a in u.agents};hist={():{}}
    ob.inspect(u,(),hist[()],['prefix',0]);splits=[]
    for i,e in enumerate(r['events'],1):
        a,b=e['pair'];p=owner[a];assert owner[b]==p and list(p)==e['path'];ids=live[p];n=u.next_id
        assert u.rewrite(a,b)==e['rule'];born=list(range(n,u.next_id));assert born==e['born']
        ids.difference_update((a,b));ids.update(born);del owner[a],owner[b];owner.update({a:p for a in born})
        cs=[ids] if born else parts(u,ids)
        if len(cs)!=1:
            old=hist.pop(p);del live[p]
            if not cs:ob.stats['prefix_extinctions']+=1
            else:
                assert len(cs)==2;ob.stats['prefix_splits']+=1
                splits.append(dict(event=i,path=p,sizes=[len(s) for s in cs]))
                for j,s in enumerate(cs):
                    q=p+(j,);live[q]=s;hist[q]=old.copy();owner.update({a:q for a in s});ob.inspect(local(u,s),q,hist[q],['prefix',i])
        else:ob.inspect(local(u,ids),p,hist[p],['prefix',i])
        ob.stats['prefix_events']+=1
    assert u.state()==r['final'];return u,live,hist,splits

def segment(root,path,hist,ob,index,round_cap=24,pop_cap=1024,event_cap=1100):
    u=clone(root);tr=[];seen={};stop='round_limit';children=[];rounds=0;lo=hi=len(u.agents)
    for rnd in range(round_cap+1):
        ps=u.active_pairs()
        if not ps:stop='normal';break
        if len(u.agents)<=CAP:
            k=canon(u)
            if k in seen:stop='cycle';break
            seen[k]=rnd
        if rnd==round_cap:break
        if len(u.agents)+2*sum(u.agents[a]!=u.agents[b] for a,b in ps)>pop_cap:stop='population_cap';break
        if len(tr)+len(ps)>event_cap:stop='event_cap';break
        split=False
        for p in ps:
            rule=u.rewrite(*p);tr.append(p);lo=min(lo,len(u.agents));hi=max(hi,len(u.agents))
            if rule!='gamma-delta':
                cs=parts(u,u.agents)
                if len(cs)!=1:
                    stop='split' if cs else 'extinction';split=True
                    for j,s in enumerate(cs):
                        q=path+(j,);v=local(u,s);h=hist.copy();ob.inspect(v,q,h,['local',index,len(tr)]);children.append((v,q,h))
                    break
            ob.inspect(u,path,hist,['local',index,len(tr)])
        if split:break
        rounds+=1
    return dict(path=path,root=root.state(),trace=tr,final=u.state(),rounds=rounds,stop=stop,range=[lo,hi],turnover=not set(root.agents)&set(u.agents)),children

def selected():
    return [r for r in load('g167_screen.json')['rows']+load('g167_extended.json')['mutations'] if max(h['active'] for h in r['hist'])>=3]

def run():
    known=certified();rows=[]
    for r in selected():
        ob=Observer(known);u,live,hist,splits=prefix(r,ob);queue=[(local(u,s),p,hist[p]) for p,s in sorted(live.items())];segs=[];initial=len(queue)
        while queue and len(segs)<12:
            v,p,h=queue.pop(0);s,cs=segment(v,p,h,ob,len(segs));segs.append(s);queue.extend(cs)
        z=dict(label=r['label'],prefix_settings=r['settings'],prefix_splits=splits,initial_branches=initial,segments=segs,unexplored_paths=[p for _,p,_ in queue],stats=dict(ob.stats),certified_hits=ob.hits,ancestral_matches=ob.matches)
        rows.append(z);print(z['label'],[(s['path'],len(s['root']['agents']),len(s['final']['agents']),s['stop'],len(s['trace'])) for s in segs],z['stats'],len(ob.hits),len(ob.matches),flush=True)
        save('g168_branches.json',dict(rows=rows,canonical_cap=CAP,known_phases=len(known)))
    return rows
if __name__=='__main__':run()
