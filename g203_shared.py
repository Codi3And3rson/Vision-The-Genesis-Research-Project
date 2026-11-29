"""Native shared-universe replay of the newly added productive transition."""
from g203_research import *
from g202_audit import replay

def run():
    z=read('g203_evidence.json');out=[]
    for e in z['edges'][z['initial_edges']:]:
        if e['label']!='g203_motif_productive':continue
        u=Universe.from_state(e['initial']);t=list(e['trace']);initial=u.state()
        for p in t:u.rewrite(*p)
        assert u.state()==e['final'];sides=[];root=set(e['child_ids'])
        for s in e['side']:
            b=z['certs'][s['cert']];ids=set(s['ids']);ids=replay(u,b['screen']['initial'],ids,b['screen']['trace'],t);assert b['status']=='nonempty_normal' and ids and not component(u,ids).active_pairs();sides.append((ids,component(u,ids).state()))
        mid=u.state();start=len(t)
        for _ in range(4):
            ps=[p for p in u.active_pairs() if p[0] in root and p[1] in root]
            if not ps:break
            for p in ps:
                n=u.next_id;u.rewrite(*p);root.difference_update(p);root.update(range(n,u.next_id));t.append(list(p))
        for ids,s in sides:assert component(u,ids).agents==Universe.from_state(s).agents and canon(component(u,ids))==canon(ready(s)) and not component(u,ids).active_pairs()
        out.append(dict(source=e['source'],target=e['target'],initial=initial,trace=t,split_steps=len(e['trace']),prefix_steps=start,continuation_steps=len(t)-start,boundary=mid,final=u.state(),side_ids=[sorted(ids) for ids,_ in sides]))
    dump('g203_shared.json',out);print('shared',[(r['source'],r['target'],r['split_steps'],r['prefix_steps'],r['continuation_steps']) for r in out]);return out
if __name__=='__main__':run()
