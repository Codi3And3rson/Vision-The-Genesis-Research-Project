"""Exact additive population extrema in disconnected products; native attainment."""
import json,itertools
from g134_demo import reference
from g135_identity import clone,State,canon
from g136_interfaces import combine,gate,cut,wirelist
from g136_cores import components

def path_to_max(row):
    z=row['core'];lo=row['min_cert']['counts'];hi=row['max_cert']['counts'];K=max(lo);events,_=reference(dict(witness=z,initial_population=row['initial']),K+max(hi)+1);x=State(z['initial'])
    for e,ev in events.items():
        if e[0]<lo[e[1]]:x.step(x.active()[frozenset(ev)],e)
    assert x.u.state()==row['min_state'];seq=[]
    for e,ev in events.items():
        if (e[0]<K and e not in x.done) or (K<=e[0]<K+hi[e[1]]):
            pair=x.active()[frozenset(ev)];n=x.u.next_id;x.step(pair,e);seq.append([list(pair),list(range(n,x.u.next_id))])
    assert len(x.u.agents)==row['maximum'];return seq

def run():
    rows=json.load(open('g136_cores.json'))['rows'];paths=[path_to_max(x) for x in rows];out=[]
    for i,j in itertools.combinations_with_replacement(range(len(rows)),2):
        a,b=rows[i],rows[j];u,groups=combine(clone(a['min_state']),clone(b['min_state']));base=clone(u);w1=next(w for w in wirelist(u) if w[0][0] in groups[0]);w2=next(w for w in wirelist(u) if w[0][0] in groups[1]);x,y=w1;c,d=w2;cut(u,x,y);cut(u,c,d);p=gate(u,(x,c,y,d),'delta');initial=u.state();u.rewrite(*p);assert u.agents==base.agents and u.wires==base.wires
        seq=[];max_total=a['maximum']+b['maximum'];peak=len(u.agents)
        for k,r,path in zip(range(2),(a,b),(paths[i],paths[j])):
            m=dict(zip(sorted(clone(r['min_state']).agents),sorted(groups[k])))
            for pair,born in path:
                q=tuple(sorted(m[x] for x in pair));n=u.next_id;u.rewrite(*q);m.update(zip(born,range(n,u.next_id)));seq.append(list(q));peak=max(peak,len(u.agents));assert peak<=max_total
        assert len(u.agents)==max_total;out.append(dict(pair=[a['id'],b['id']],initial=initial,gate=list(p),sequence=seq,maximum=max_total,minimum=a['minimum']+b['minimum'],attainment_steps=len(seq),root_upper_bound=max_total+2));print(a['id'],b['id'],max_total,len(seq),flush=True)
    return out
if __name__=='__main__':json.dump({'rows':run()},open('g136_product.json','w'),indent=2)
