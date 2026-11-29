"""Find paired parent configurations differing only at the four tapped auxiliary endpoints."""
import json,itertools,random
import networkx as nx
from g135_identity import clone,canon,mixed_cycle,cycle_step
from g135_mutants import correspondence
from g136_interfaces import cut,wirelist
from g136_cores import components,extrema
from g123_routing import fixed_transducer
from g119_period import phase_graph
from g110_passive import passive

def ends(u,p):
    e=[u.wires.get((z,i)) for z in p for i in (1,2)]
    if None in e or len(set(e))!=4 or any(x[0] in p for x in e):return None
    return e

def valid(u):return [p for p in u.active_pairs() if u.agents[p[0]]==u.agents[p[1]] and ends(u,p)]

def classify(u,rng,limit=96):
    initial=u.state();seen={};tr=[]
    for _ in range(limit):
        cy=mixed_cycle(u)
        if cy:
            old=len(u.agents);pump=[]
            for _ in range(8):cy,p=cycle_step(u,cy);pump.append(p)
            assert len(u.agents)==old+16
            return dict(status='growth',prefix=tr,pump=pump,cycle_population=old)
        if len(u.agents)>160:return dict(status='population_limit')
        key=canon(u)
        if key in seen:
            state,k=seen[key];v=clone(state);period=tr[k:];m=correspondence(v,u)
            assert set(v.active_pairs())<=set(period)
            t=fixed_transducer(v,period,m);g=phase_graph(t)
            if not nx.is_strongly_connected(g):return dict(status='non_scc_return')
            hi=extrema(g,t['weights']);lo=extrema(g,[-w for w in t['weights']]);return dict(status='bounded',initial=initial,entry=state,prefix=tr[:k],trace=period,mapping=m,minimum=len(v.agents)-lo['extra'],maximum=len(v.agents)+hi['extra'],root_bound=len(v.agents)+hi['extra']+2*sum(1 for p in tr[:k] if p),phase_edges=[[a,b,d['lag']] for a,b,d in g.edges(data=True)],passive=len(passive(v)[0]))
        seen[key]=(u.state(),len(tr));ps=u.active_pairs()
        if not ps:return dict(status='terminal',prefix=tr,terminal_population=len(u.agents))
        rng.shuffle(ps)
        for p in ps:u.rewrite(*p);tr.append(p)
    return dict(status='epoch_limit')

def pairing(sp,e):return {frozenset((e[0],e[2 if sp=='delta' else 3])),frozenset((e[1],e[3 if sp=='delta' else 2]))}

def run():
    rng=random.Random(139001);rows=[];stats={};seen=set();positive=[]
    for core in json.load(open('g136_cores.json'))['rows']:
        u=clone(core['core']['initial'])
        for k in range(len(core['core']['trace'])):
            for p in valid(u):
                e=ends(u,p);sp=u.agents[p[0]]
                for j in (1,2,3):
                    e2=e[:];e2[0],e2[j]=e2[j],e2[0]
                    if pairing(sp,e)==pairing(sp,e2):continue
                    v=clone(u)
                    for a,b in zip([(z,i) for z in p for i in (1,2)],e):cut(v,a,b)
                    for a,b in zip([(z,i) for z in p for i in (1,2)],e2):v.connect(a,b)
                    key=(canon(u),canon(v));
                    if key in seen:continue
                    seen.add(key);res=classify(clone(v),rng);s=res['status'];stats[s]=stats.get(s,0)+1
                    row=dict(core=core['id'],phase=k,gate=p,swap=j,**res)
                    if s=='bounded':
                        row.update(parent=u.state(),alternative=v.state(),certificate=res,original_max=core['maximum'],original_min=core['minimum'],original_gate_ends=e,alternative_gate_ends=e2)
                        positive.append(row);print('bounded',core['id'],k,p,j,res['maximum'],core['maximum'],len(res['prefix']),flush=True)
                    rows.append(row)
            u.rewrite(*core['core']['trace'][k])
    return dict(stats=stats,rows=rows,positives=positive)
if __name__=='__main__':
    z=run();json.dump(z,open('g139_search.json','w'));print(z['stats'],flush=True)
