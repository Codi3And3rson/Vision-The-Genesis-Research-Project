"""Search minimal single-core targets for a mixed-born completion gate."""
import json,itertools
from g137_inverse import *
def run():
    rows=[];counts=[]
    for r in json.load(open('g136_cores.json'))['rows']:
        u=clone(r['min_state']);ws=wirelist(u);attempts=0;found=0
        for (x,y),(c,d) in itertools.combinations(ws,2):
            for sp in ('gamma','delta'):
                for a,b in ((x,y),(y,x)):
                    for e,f in ((c,d),(d,c)):
                        v=clone(u);cut(v,x,y);cut(v,c,d);g=gate(v,(a,e,b,f) if sp=='delta' else (a,e,f,b),sp);attempts+=1
                        for sq in squares(v):
                            if len(set(sq)&set(g))!=1:continue
                            root,p,m=compress(v,sq);w=clone(root);w.rewrite(*p);q=tuple(sorted(m[x] for x in g));w.rewrite(*q);assert w.agents=={m[a]:s for a,s in u.agents.items()} and w.wires=={(m[a],i):(m[b],j) for (a,i),(b,j) in u.wires.items()};assert canon(root)!=canon(u)
                            born=[a for a in w.agents if a not in root.agents];assert len(born)==3;assert len(root.agents)==r['minimum'];found+=1;rows.append(dict(id=r['id'],initial=root.state(),target=u.state(),mapping={a:m[a] for a in u.agents},sequence=[p,q],surviving_births=born,root_upper_bound=r['maximum']+2))
        counts.append(dict(id=r['id'],attempts=attempts,found=found));print(r['id'],attempts,found,flush=True)
    return dict(rows=rows,counts=counts)
if __name__=='__main__':json.dump(run(),open('g137_single.json','w'),indent=2)
