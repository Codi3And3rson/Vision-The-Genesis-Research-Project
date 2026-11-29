"""Creation-born compensation gates; native realization search."""
from g120_compensation import *
from g119_synthesis import fair

def seeds(n,attempts,seed):
    rng=random.Random(seed);seen=set()
    for i in range(attempts):
        u=Universe(capacity=8192,fuel=1000000)
        for t in ('gamma','delta','delta','gamma')+tuple(rng.choice(('gamma','delta')) for _ in range(n-4)):u.new_agent(t)
        u.connect((1,0),(2,0));u.connect((1,rng.choice((1,2))),(3,0));u.connect((2,rng.choice((1,2))),(4,0))
        start=5
        if n>=8 and i%2:u.connect((5,0),(6,0));start=7
        slots=[(a,j) for a in range(1,start) for j in (1,2) if (a,j) not in u.wires]
        for a in range(start,n+1):
            x=rng.choice(slots);slots.remove(x);u.connect(x,(a,0));slots.extend(((a,1),(a,2)))
        rng.shuffle(slots);bias=(0,1,-1)[i%3]
        while slots:
            x=slots.pop();ys=[y for y in slots if sign(u.agents[x[0]],x[1])*sign(u.agents[y[0]],y[1])==bias] if bias else slots
            y=rng.choice(ys or slots);slots.remove(y);u.connect(x,y)
        k=canon(u)
        if len(k)!=1 or k in seen:continue
        seen.add(k);assert not passive(u)[0];yield u

def trace_analysis(u,trace):
    c=Raw(u);weights=[];clean=True;chains=[];best=[];clean_best=[];released=0
    for j,p in enumerate(trace):
        p=tuple(p);w=2 if c.u.agents[p[0]]!=c.u.agents[p[1]] else -2;weights.append(w);before=set(c.u.active_pairs());c.step(p);clean=clean and not passive(c.u)[0] and not mixed_cycle(c.u)
        if w==-2:released+=bool(set(c.u.active_pairs())-(before-{p}))
        opts=[chains[a]+[j] for a in c.parents[j] if weights[a]!=w];chain=max(opts,key=len,default=[j]);chains.append(chain)
        if len(chain)>len(best):best=chain
        if clean and len(chain)>len(clean_best):clean_best=chain
    return dict(weights=weights,parents=[sorted(p) for p in c.parents],longest=best,clean_longest=clean_best,release_events=released)

def experiment():
    stats=Counter();rows=[];hist=Counter();examples={};controls=[]
    for n in (6,8,12,16,20,24):
        for u in seeds(n,100,120100+n):
            stats['generated']+=1
            if mixed_cycle(u):stats['initial_growth']+=1;continue
            v=clone(u);birth=v.next_id;v.rewrite(1,2);gates=[p for p in v.active_pairs() if v.agents[p[0]]==v.agents[p[1]] and (3 in p or 4 in p) and max(p)>=birth];assert len(gates)==2
            stats['double_gate']+=1;a=clone(v)
            for p in gates:a.rewrite(*p)
            if passive(a)[0] or mixed_cycle(a) or passive(v)[0] or mixed_cycle(v):stats['unsafe_compensation']+=1;continue
            stats['qualified']+=1;idx=len(rows);z=fair(u,120200+idx,limit=160,bound=128);s=trace_analysis(u,z['trace']);stats[z['status']]+=1;stats['events']+=len(z['trace']);stats['growth_steps']+=len(z['growth_steps']);stats.update(z['stats']);stats['direct_supports']+=sum(map(len,s['parents']));stats['clean_alternating4']+=len(s['clean_longest'])>=4;stats['clean_alternating6']+=len(s['clean_longest'])>=6;hist[n,z['status']]+=1
            stats['longest_clean_chain']=max(stats['longest_clean_chain'],len(s['clean_longest']));r=dict(n=n,initial=u.state(),gates=gates,path=z,causal=s);rows.append(r)
            if len(s['clean_longest'])>len(examples.get('longest',{}).get('causal',{}).get('clean_longest',[])):examples['longest']=r
            if z['status']=='return':
                k=z['return_start'];a=clone(u)
                for p in z['trace'][:k]:a.rewrite(*p)
                trace=z['trace'][k:];r['period']=certify(a,trace,16);r['unrestricted']=quotient(a,limit=512,bound=128)
        print(n,dict(stats),flush=True)
    selected=sorted(range(len(rows)),key=lambda i:(-len(rows[i]['causal']['clean_longest']),i))[:24]
    for i in selected:
        r=rows[i];u=clone(r['initial']);z=window(u,limit=96,extra=6);stats['window_'+z['status']]+=1;stats['window_nodes']+=len(z['nodes']);stats['window_edges']+=len(z['arcs']);controls.append(dict(index=i,window=z))
        if z['cycle']:stats['window_candidate']+=1
    qcontrols=[]
    for n in (6,8,12,16,20,24):
        for i in [i for i,r in enumerate(rows) if r['n']==n and r['path']['status']=='terminal'][:2]:
            u=clone(rows[i]['initial']);q=quotient(u,limit=256,bound=64);f=full(u,limit=1024,bound=128) if q['status'].startswith('bounded') else None;stats['quotient_'+q['status']]+=1
            if f is not None:assert f['peak']==q['peak'];stats['peak_matches']+=1;stats['quotient_states']+=q['nodes'];stats['quotient_edges']+=len(q['arcs'])
            qcontrols.append(dict(index=i,quotient=q,full=f))
    return dict(stats=dict(stats),hist=[list(k)+[v] for k,v in sorted(hist.items())],rows=rows,examples=examples,windows=controls,quotients=qcontrols)
if __name__=='__main__':
    z=experiment();write('g120_native.json',z);print(z['stats'],flush=True)
