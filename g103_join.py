"""Bounded common-descendant search. A meeting gives a conversion proof, not a recurrent trajectory."""
from g103_equivalence import *
from g096_closure import enumerate_small
from g102_screen import screen,replay_cert

def forward(s,depth=8,bound=18,limit=500):
    u=fresh(s);root=canon(u);states={root:(u.state(),[])};q=deque([root]);c=Counter()
    while q:
        k=q.popleft();s,ps=states[k];v=fresh(s);c['expanded']+=1
        if len(ps)>=depth:c['depth_cut']+=1;continue
        for p in v.active_pairs():
            w=fork(v);w.rewrite(*p);c['edges']+=1
            if len(w.agents)>bound:c['population_cut']+=1;continue
            h=canon(w)
            if h in states:continue
            if len(states)>=limit:c['state_cut']+=1;continue
            states[h]=(w.state(),ps+[p]);q.append(h)
    return states,dict(c)

def make_frontiers():
    cores=[];index={}
    for u in enumerate_small(2):
        w=screen(u)
        if not w:continue
        states,c=forward(u.state(),depth=10,bound=18,limit=1500)
        i=len(cores);cores.append(dict(initial=u.state(),witness=w,counts=c,states=len(states)))
        for k,(s,ps) in states.items():
            # Preserve the shortest core-side sequence.
            if k not in index or len(ps)<len(index[k][2]):index[k]=(i,s,ps)
    return cores,index

def join(s,index,depth=10,bound=22,limit=350):
    u=fresh(s);root=canon(u);states={root:(u.state(),[])};q=deque([root]);c=Counter()
    while q:
        k=q.popleft();s,ps=states[k];v=fresh(s);c['expanded']+=1
        if k in index:
            i,t,tail=index[k];return dict(status='parity_minimum',index=i,source_pairs=ps,core_pairs=tail,meeting=s,core_meeting=t,counts=dict(c),states=len(states))
        if len(ps)>=depth:c['depth_cut']+=1;continue
        for p in v.active_pairs():
            w=fork(v);w.rewrite(*p);c['edges']+=1
            if len(w.agents)>bound:c['population_cut']+=1;continue
            h=canon(w)
            if h in states:continue
            if len(states)>=limit:c['state_cut']+=1;continue
            states[h]=(w.state(),ps+[p]);q.append(h)
    return dict(status='no_meeting',counts=dict(c),states=len(states))

if __name__=='__main__':
    import sys
    lo,hi=map(int,sys.argv[1:]);cores,idx=make_frontiers();print('core frontier',len(idx),[r['states'] for r in cores],flush=True)
    allrows=json.load(open('g103_cores_0_50.json'))+json.load(open('g103_cores_50_end.json'));rows=[]
    for i,r in enumerate(allrows):
        if not lo<=i<hi:continue
        z=join(r['core'],idx);z.update(record=i);rows.append(z)
    json.dump(dict(cores=cores,frontier=len(idx),rows=rows),open(f'g103_join_{lo}_{hi}.json','w'),separators=(',',':'));print(Counter(x['status'] for x in rows),sum(x['counts']['expanded'] for x in rows),flush=True)
