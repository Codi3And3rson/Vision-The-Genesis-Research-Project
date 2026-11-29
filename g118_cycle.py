"""Cycle-free native causal synthesis. Observer only; kernel unchanged."""
from collections import Counter
from itertools import combinations
import random
import networkx as nx
from g106_flow import directed,mixed_cycle,cycle_step,cycle_check,clone,mixed_pairs,canon
from g107_cycles import splice
from g103_polarity import sign
from g104_defects import defect
from g110_passive import core_forest,passive
from g110_weighted import quotient,full
from g111_forest import forest_sample
from g105_erasure import read,write
from genesis_kernel import Universe

def ann_prediction(u,p):
    assert not mixed_cycle(u) and u.agents[p[0]]==u.agents[p[1]]
    dead=set(p); old,_=directed(u);new=splice(u,p)
    live={a:k for a,k in u.agents.items() if a not in dead}
    old_edges=[(x,y) for es in old.values() for x,y in es if x[0] not in dead and y[0] not in dead]
    arcs=[]
    for x,y in new:
        s,t=sign(live[x[0]],x[1]),sign(live[y[0]],y[1])
        if s!=t:arcs.append((x,y) if s==1 else (y,x))
    def witness(add):
        es=old_edges+list(add);g=nx.DiGraph();g.add_nodes_from(live);g.add_edges_from((x[0],y[0]) for x,y in es)
        for scc in nx.strongly_connected_components(g):
            if len({live[x] for x in scc})<2:continue
            e=next((x,y) for x,y in es if x[0] in scc and y[0] in scc and live[x[0]]=='gamma' and live[y[0]]=='delta')
            route=nx.shortest_path(g,e[1][0],e[0][0]);edges=[e]
            for a,b in zip(route,route[1:]):edges.append(next((r,s) for r,s in es if r[0]==a and s[0]==b))
            return edges
        return None
    assert witness([]) is None
    cert=witness(arcs);minimal=[]
    if cert:
        for n in range(1,len(arcs)+1):
            for sub in combinations(arcs,n):
                if witness(sub) and not any(set(z)<=set(sub) for z in minimal):minimal.append(sub)
    return dict(new=new,cycle=cert,minimal=minimal,old_crossing=bool(cert and not any(live[x[0]]!=live[y[0]] and x[1]==y[1]==0 for x,y in arcs)),release=[tuple(sorted((x[0],y[0]))) for x,y in new if x[1]==y[1]==0])

def verify_ann(u,p):
    pred=ann_prediction(u,p);v=clone(u);v.rewrite(*p);dead=set(p)
    expected={tuple(sorted((x,y))) for x,y in u.wires.items() if x[0] not in dead and y[0] not in dead}|set(pred['new'])
    assert expected=={(x,y) for x,y in v.wires.items() if x<y}
    assert bool(pred['cycle'])==bool(mixed_cycle(v))
    if pred['cycle']:cycle_check(v,pred['cycle'])
    assert set(pred['release'])==set(v.active_pairs())-(set(u.active_pairs())-{tuple(p)})
    return pred,v

def gated(n,attempts,seed):
    rng=random.Random(seed);seen=set()
    for i in range(attempts):
        u=Universe(capacity=8192,fuel=1000000);k=rng.choice(('gamma','delta'));target=(('gamma','delta'),('gamma','gamma'),('delta','delta'))[i%3]
        for t in (k,k)+target+tuple(rng.choice(('gamma','delta')) for _ in range(n-4)):u.new_agent(t)
        u.connect((1,0),(2,0));j=2 if k=='gamma' else 1
        u.connect((1,1),(3,0));u.connect((2,j),(4,0));r=5
        for _ in range(rng.randrange((n-4)//2+1)):
            u.connect((r,0),(r+1,0));r+=2
        slots=[(a,p) for a in range(1,r) for p in (1,2) if (a,p) not in u.wires]
        for a in range(r,n+1):
            s=rng.choice(slots);slots.remove(s);u.connect((a,0),s);slots.extend(((a,1),(a,2)))
        density=(1.,1.,.85)[(i//3)%3];bias=(0,1,-1)[(i//9)%3];rng.shuffle(slots)
        while len(slots)>1:
            x=slots.pop()
            if rng.random()>density:continue
            choices=[y for y in slots if sign(u.agents[x[0]],x[1])*sign(u.agents[y[0]],y[1])==bias] if bias else slots
            y=rng.choice(choices or slots);slots.remove(y);u.connect(x,y)
        assert not passive(u)[0];key=canon(u)
        if key not in seen:seen.add(key);yield u

def trajectory(u,mixed_first=False,limit=128,bound=96):
    v=clone(u);trace=[];seen=set();c=Counter();born=set();peak=len(v.agents)
    while True:
        key=canon(v)
        if mixed_cycle(v):status='growth';break
        if not v.active_pairs():status='terminal';break
        if key in seen:status='return';break
        seen.add(key)
        if len(trace)>=limit or len(v.agents)>bound:status='budget';break
        p=min(v.active_pairs(),key=lambda p:((v.agents[p[0]]!=v.agents[p[1]])!=mixed_first,p));old=v
        if v.agents[p[0]]!=v.agents[p[1]]:
            v=clone(old);v.rewrite(*p);assert not mixed_cycle(v);c['mixed']+=1
        else:
            r,v=verify_ann(old,p);c['ann']+=1;c['unsafe_ann']+=bool(r['cycle']);c['release_events']+=bool(r['release']);c['released_pairs']+=len(r['release'])
            if r['release'] and set(p)<=born:c['newborn_gate_release']+=1
        born.update(set(v.agents)-set(old.agents));trace.append(list(p));peak=max(peak,len(v.agents))
    extra=[]
    if status=='growth':
        w=clone(v);cy=mixed_cycle(w)
        for _ in range(8):cy,p=cycle_step(w,cy);extra.append(list(p))
        assert len(w.agents)==len(v.agents)+16
    return dict(status=status,trace=trace,stats=dict(c),peak=peak,terminal=v.state(),growth_steps=extra)

def survey():
    c=Counter();rows=[];examples={};seen=set();hist=Counter()
    for n in (6,8,12,16,20):
        for mode,gen in [('gate',gated(n,240,118000+n)),('forest',forest_sample(n,120,118100+n))]:
            for u in gen:
                c['generated']+=1;k=canon(u)
                if len(k)!=1:c['disconnected']+=1;continue
                if k in seen:c['duplicate']+=1;continue
                seen.add(k)
                if mixed_cycle(u):c['initial_growth']+=1;continue
                c['cycle_free']+=1;c['both_defect']+=all(defect(u)[0]);c['mixed_present']+=bool(mixed_pairs(u))
                for p in u.active_pairs():
                    if u.agents[p[0]]!=u.agents[p[1]]:
                        v=clone(u);v.rewrite(*p);assert not mixed_cycle(v);c['initial_mixed_checks']+=1;continue
                    r,v=verify_ann(u,p);c['initial_ann_checks']+=1;c['ann_with_mixed_present']+=bool(mixed_pairs(u));c['initial_unsafe_ann']+=bool(r['cycle']);c['initial_release']+=bool(r['release'])
                    if r['cycle']:
                        c['single_splice']+=any(len(s)==1 for s in r['minimal']);c['two_splice']+=all(len(s)==2 for s in r['minimal']);c['old_crossing']+=r['old_crossing']
                        for name,flag in [('old_crossing',r['old_crossing']),('two_splice',all(len(s)==2 for s in r['minimal'])),('mixed_present',bool(mixed_pairs(u)))]:
                            if flag:examples.setdefault(name,dict(initial=u.state(),pair=p,prediction=r,terminal=v.state()))
                if mode=='gate':
                    r,v=verify_ann(u,(1,2));assert (3,4) in r['release'];c['designated_releases']+=1;c['designated_safe_release']+=not r['cycle']
                a=trajectory(u);c[a['status']]+=1;c['path_steps']+=len(a['trace']);c['growth_steps']+=len(a['growth_steps']);c.update(a['stats']);hist[n,mode,a['status']]+=1
                if a['stats'].get('newborn_gate_release'):examples.setdefault('newborn_release',dict(initial=u.state(),path=a))
                rows.append(dict(n=n,mode=mode,initial=u.state(),path=a))
            print(n,mode,dict(c),flush=True)
    return dict(stats=dict(c),hist=[list(k)+[v] for k,v in sorted(hist.items())],rows=rows,examples=examples)

def window(u,limit=96,extra=6):
    nodes=[u.state()];keys={canon(u):0};arcs=[];c=Counter();parents=[None];exits=[];cap=len(u.agents)+extra;i=0
    while i<len(nodes) and i<limit:
        v=clone(nodes[i]);assert not passive(v)[0] and not mixed_cycle(v);c['expanded']+=1
        for p in v.active_pairs():
            c['options']+=1
            if v.agents[p[0]]!=v.agents[p[1]]:w=clone(v);w.rewrite(*p);assert not mixed_cycle(w);released=[]
            else:r,w=verify_ann(v,p);released=r['release']
            if mixed_cycle(w):
                c['growth_exit']+=1
                if not exits:exits.append(dict(node=i,pair=p,terminal=w.state(),cycle=mixed_cycle(w)))
                continue
            if passive(w)[0]:c['shed_exit']+=1;continue
            if len(w.agents)>cap:c['population_exit']+=1;continue
            k=canon(w)
            if k not in keys:keys[k]=len(nodes);nodes.append(w.state());parents.append((i,p))
            arcs.append([i,keys[k],list(p),bool(released)]);c['retained']+=1;c['release_retained']+=bool(released)
        i+=1
    g=nx.DiGraph();g.add_nodes_from(range(len(nodes)));g.add_edges_from((a,b) for a,b,p,r in arcs);cy=None
    if not nx.is_directed_acyclic_graph(g):cy=nx.find_cycle(g)
    if exits:
        e=exits[0];j=e['node'];seq=[e['pair']]
        while parents[j] is not None:j,p=parents[j];seq.append(p)
        seq.reverse();e['path']=seq;w=clone(u)
        for p in seq:w.rewrite(*p)
        assert mixed_cycle(w) and canon(w)==canon(clone(e['terminal']))
    status='cycle' if cy else 'node_budget' if i<len(nodes) else 'window_acyclic'
    return dict(status=status,stats=dict(c),nodes=nodes,arcs=arcs,cycle=cy,exits=exits,longest=nx.dag_longest_path_length(g) if cy is None else None)

def closures():
    data=read('g118_survey.json')['rows'];c=Counter();rows=[];selected=Counter()
    for r in data:
        u=clone(r['initial']);s=r['path']['status'];k=(r['n'],r['mode'],s)
        if selected[k]>=3:continue
        selected[k]+=1;c['roots']+=1
        w=window(u);c[w['status']]+=1;c.update(w['stats']);c['nodes']+=len(w['nodes']);c['roots_growth_exit']+=bool(w['exits']);c['longest']=max(c['longest'],w['longest'] or 0)
        q=f=None
        if s=='terminal' or w['cycle']:
            q=quotient(u,limit=256,bound=64);c['quotient_'+q['status']]+=1
            if q['status'].startswith('bounded'):
                c['quotient_nodes']+=q['nodes'];c['quotient_arcs']+=len(q['arcs']);f=full(u,limit=1024,bound=128)
                if f is not None:assert f['peak']==q['peak'];c['peak_matches']+=1
                else:c['full_budget']+=1
        b=trajectory(u,True);c['opposite_'+b['status']]+=1;c['opposite_steps']+=len(b['trace']);assert not ({s,b['status']}=={'terminal','growth'})
        rows.append(dict(initial=u.state(),n=r['n'],mode=r['mode'],original=s,window=w,quotient=q,full=f,opposite=b))
        print('closure',len(rows),w['status'],s,q['status'] if q else '-',flush=True)
    return dict(stats=dict(c),rows=rows)

if __name__=='__main__':
    import sys
    name=sys.argv[1];r=globals()[name]();write('g118_'+name+'.json',r);print(r['stats'],flush=True)
