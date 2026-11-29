"""Track independent component ancestry through complete native rounds."""
from g166_research import *

def lineage(root,trace,F,extra=6,pop_cap=640):
    reg={};r=Tagged(root,reg);s=Tagged(root,reg);selected=[]
    for p in trace:selected.append(r.step(tuple(p)))
    assert F in components(r.u);labels={tag:int(a in F) for a,tag in r.tags.items()}
    events=[];rounds=0
    while not set(selected)<=set(events):
        ps=s.u.active_pairs();assert ps;rounds+=1
        for p in ps:events.append(s.step(p))
        assert rounds<=len(trace)
    stats=collections.Counter()
    def tracked_step(obj,p):
        old=set(obj.tags.values());e=obj.event(p);assert labels[e[0]]==labels[e[1]];c=labels[e[0]];obj.step(p)
        for tag in set(obj.tags.values())-old:labels[tag]=c
        stats['daughter_events' if c else 'remainder_events']+=1
    def census(obj):
        by=[set(),set()]
        for a,tag in obj.tags.items():by[labels[tag]].add(a)
        assert all(len({labels[obj.tags[a]] for a in part})==1 for part in components(obj.u))
        assert 12<=len(by[1])<=52
        return [len(g) for g in by]
    initial=census(r);initial_tags={tag for tag,c in labels.items() if c==1}
    for e in events:
        if e in selected:continue
        inv={tag:a for a,tag in r.tags.items()};p=tuple(sorted(inv[x] for x in e));tracked_step(r,p)
    assert r.tagged_state()==s.tagged_state();hist=[census(s)];ends=[];suffix=[]
    for _ in range(extra):
        ps=s.u.active_pairs();assert ps
        if len(s.u.agents)+2*sum(s.u.agents[a]!=s.u.agents[b] for a,b in ps)>pop_cap:break
        for p in ps:tracked_step(s,p);suffix.append(p)
        hist.append(census(s));ends.append(len(suffix))
    return dict(release_population=initial,embedding_rounds=rounds,embedding_events=len(events),extra_rounds=len(ends),suffix=suffix,ends=ends,history=hist,stats=dict(stats),daughter_turnover=not initial_tags&set(s.tags.values()))

def run():
    rows=[]
    for label,rs in [('active',load('g164_controls.json')['rows']),('mixed_age',load('g163_controls.json')['rows'][::4])]:
        for i,r in enumerate(rs):
            x=lineage(clone(r['root']),r['trace'],set(r['daughter_ids']));x.update(label=f'{label}_{i}',root=r['root'],trace=r['trace'],daughter_ids=r['daughter_ids']);rows.append(x)
    save('g166_lineage.json',dict(rows=rows))
    P=clone(load('g164_controls.json')['rows'][11]['root']);z=wave_run(P,rounds=120,pop_cap=640,event_cap=2500);z.update(label='active_11_extended');save('g166_extended.json',z);print('extended',z['stop'],len(z['ends']),len(z['trace']),z['finite_bound'],z['hist'][-1],flush=True)
    print('lineages',len(rows),sum(r['extra_rounds'] for r in rows),sum(r['stats']['daughter_events'] for r in rows),sum(r['stats']['remainder_events'] for r in rows),sum(r['daughter_turnover'] for r in rows),flush=True)
if __name__=='__main__':run()
