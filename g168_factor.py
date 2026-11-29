"""Native factorization after irreversible component separation."""
from g168_research import *

def audit(r):
    u=clone(r['root']);u.capacity=10000;u.fuel=1000000
    for i,e in enumerate(r['events'],1):
        u.rewrite(*e['pair'])
        cs=parts(u,u.agents)
        if len(cs)==2:break
    assert len(cs)==2
    split=clone(u);projections=[];refs=[]
    for j,s in enumerate(cs):
        v=local(split,s);start=v.state();m={a:a for a in s};tr=[]
        for e in r['events'][i:]:
            if e['path'][0]!=j:continue
            p=tuple(m[a] for a in e['pair']);n=v.next_id;assert v.rewrite(*p)==e['rule'];tr.append(p)
            for a in e['pair']:del m[a]
            m.update(zip(e['born'],range(n,v.next_id)))
        projections.append(dict(root=start,trace=tr,final=v.state()));refs.append(m)
    ref=clone(r['final']);assert set().union(*(set(m) for m in refs))==set(ref.agents)
    for order in [(0,1),(1,0)]:
        w=clone(split);total={}
        for j in order:
            z=projections[j];v=clone(z['root']);m={a:a for a in v.agents}
            for p in z['trace']:
                q=tuple(m[a] for a in p);n=w.next_id;rn=v.next_id;assert w.rewrite(*q)==v.rewrite(*p)
                for a in p:del m[a]
                m.update(zip(range(rn,v.next_id),range(n,w.next_id)))
            assert v.state()==z['final'];total.update({a:m[b] for a,b in refs[j].items()})
        assert verify_mapping(ref,w,total)
    return dict(label=r['label'],split_event=i,projections=projections,orders=2,events=sum(len(z['trace']) for z in projections))
if __name__=='__main__':
    rows=[audit(r) for r in selected()];save('g168_factor.json',dict(rows=rows));print([(r['label'],r['events']) for r in rows])
