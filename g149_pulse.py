"""One-shot native release control; no scheduler filtering after initialization."""
import json,random
from pathlib import Path
from g149_routing import MAXIMUM,provenance
from g143_guard import insert,discharge,classify,wires,same,KINDS
from g135_identity import State,clone
from g134_demo import reference

CACHE={}
def run(r,src,kind,seed):
    rng=random.Random(seed);w=r['witness'];T=len(w['trace']);d=r['degree'];u=clone(w['initial']);p=State(u);a,b=w['trace'][src];source=((a,0),(b,0));source=tuple(sorted(source));other=rng.choice([e for e in wires(u) if e!=source]);g=insert(u,source,other,kind);ids=set(g['ids']);root=u.state();assert tuple(sorted((a,b))) not in u.active_pairs();key=r['id'];
    if key not in CACHE:
        ev,_=reference(dict(witness=w,initial_population=len(p.u.agents)),max(5,160//T+3));_,influence=provenance(w,d,max(5,160//T+3));CACHE[key]=({frozenset(q):e for e,q in ev.items()},influence)
    lookup,influence=CACHE[key];trace=[];guard_steps=0;ordinary_before=0;first_source=None;first_descendant=None;released=None;peak=len(u.agents);maxbound=d*MAXIMUM[r['id']]+(6 if kind.startswith('latent') else 2)
    for j in range(160):
        ps,gs=classify(u,ids);assert ps or gs;q=rng.choice(ps+gs);n=u.next_id;rule=u.rewrite(*q);trace.append(q)
        if q in gs:ids.difference_update(q);ids.update(range(n,u.next_id));guard_steps+=1
        else:
            tok=p.pair(q);e=lookup[tok];p.u.next_id=n;p.step(q,e)
            if e==(0,src):assert first_source is None;first_source=j+1
            elif first_source is None:ordinary_before+=1;assert not (influence[e[0]*T+e[1]]>>src&1)
            elif first_descendant is None and influence[e[0]*T+e[1]]>>src&1:first_descendant=j+1
        if released is None and (first_source is not None or tuple(sorted((a,b))) in u.active_pairs()):released=j+1
        v,_,_=discharge(u,ids);assert same(v,p.u);peak=max(peak,len(u.agents));assert peak<=maxbound
    assert not ids and first_source is not None and released is not None and first_descendant is not None
    return dict(id=r['id'],degree=d,mode=r['mode'],source=src,kind=kind,seed=seed,guard_steps=guard_steps,ordinary_before_source=ordinary_before,release_at=released,source_at=first_source,descendant_at=first_descendant,checks=len(trace),peak=peak,bound=maxbound,root=root,trace=trace,output=u.state())
if __name__=='__main__':
    rows=[]
    for r in json.loads(Path('g148_cover.json').read_text())['representatives']:
        if r['mode']!='symmetric':continue
        for src in range(r['degree']):
            for kind in KINDS:
                z=run(r,src,kind,149800+len(rows));rows.append(z);print(z['id'],src,kind,z['release_at'],z['source_at'],z['descendant_at'],flush=True);Path('g149_pulse.json').write_text(json.dumps(dict(rows=rows),indent=2)+'\n')
