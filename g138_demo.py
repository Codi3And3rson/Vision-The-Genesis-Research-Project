"""Standalone G-138 reproduction, standard library and original kernel only."""
import json,random
from pathlib import Path
from genesis_kernel import Universe
from g137_demo import connected_parts
ROOT=Path(__file__).resolve().parent

def load(p):return json.loads((ROOT/p).read_text())
def replay(r):
    u=Universe.from_state(r['initial']);initial=set(u.agents);births={};pops=[len(u.agents)]
    for k,p in enumerate(r['sequence']):
        n=u.next_id;u.rewrite(*p);births.update({i:k for i in range(n,u.next_id)});pops.append(len(u.agents))
    assert u.state()==r['output'];return u,initial,births,pops

def mapping(a,b):
    # Deterministic port-labelled graph traversal, trying each candidate root.
    m={};used=set()
    for part in connected_parts(a):
        x=min(part);found=None
        for y in sorted(set(b.agents)-used):
            stack=[(x,y)];d={};rev={};ok=True
            while stack:
                i,j=stack.pop()
                if i in d:
                    if d[i]!=j:ok=False;break
                    continue
                if j in rev or j in used or a.agents[i]!=b.agents[j]:ok=False;break
                d[i]=j;rev[j]=i
                for p in range(3):
                    v=a.wires.get((i,p));w=b.wires.get((j,p))
                    if (v is None)!=(w is None) or v is not None and v[1]!=w[1]:ok=False;break
                    if v is not None:stack.append((v[0],w[0]))
                if not ok:break
            if ok and set(d)==part:found=d;break
        assert found is not None;m.update(found);used.update(found.values())
    assert set(m)==set(a.agents) and set(m.values())==set(b.agents)
    assert b.wires=={(m[x],p):(m[y],q) for (x,p),(y,q) in a.wires.items()};return m

def run():
    r=load('g138_extend.json')['rows'][-1];u,initial,births,pops=replay(r);parts=connected_parts(u);surv=sorted(len(p-initial) for p in parts);assert surv==[4,6];assert len(births)==16
    old=load('g137_seed.json');v=Universe.from_state(old['witness']['initial']);
    for p in old['assembly']['sequence']:v.rewrite(*p)
    m=mapping(v,u);daughter=u.state();path=[]
    for p in old['peak_sequence']:
        q=tuple(sorted(m[i] for i in p));n=u.next_id;nn=v.next_id;assert u.rewrite(*q)==v.rewrite(*p);m.update(zip(range(nn,v.next_id),range(n,u.next_id)));path.append(q)
    assert len(u.agents)==len(v.agents)==104
    rng=random.Random(138004);u=Universe.from_state(daughter);peak=len(u.agents)
    for _ in range(4096):
        p=rng.choice(u.active_pairs());u.rewrite(*p);assert len(connected_parts(u))==2;assert 24<=len(u.agents)<=104;peak=max(peak,len(u.agents))
    ss=[]
    for row in load('g138_signals.json')['rows']:
        for b in row['branches']:
            w=Universe.from_state(b['initial']);initial=set(w.agents);born=set()
            for i,p in enumerate(b['sequence']):
                n=w.next_id;w.rewrite(*p)
                if i==3:born=set(range(n,w.next_id));assert set(b['signal'])<=born and not set(b['signal'])&initial
            assert w.state()==b['output'];ss.append([row['variant'],b['symbol'],b['recurrent_product_ceiling']])
    return dict(assembly_population=pops,surviving_newborns=surv,total_births=len(births),product_maximum=104,peak_attainment_steps=len(path),conservative_root_upper_bound=r['root_upper_bound'],random_steps=4096,random_peak=peak,selector_branches=ss)
if __name__=='__main__':print(json.dumps(run(),indent=2))
