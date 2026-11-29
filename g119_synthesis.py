"""Two-species causal-gate synthesis and fair epoch returns."""
from g119_period import *

def generate(n,attempts,seed):
    rng=random.Random(seed);seen=set()
    for i in range(attempts):
        u=Universe(capacity=8192,fuel=1000000)
        for t in ('gamma','gamma','delta','delta','gamma','delta','gamma','delta')+tuple(rng.choice(('gamma','delta')) for _ in range(n-8)):u.new_agent(t)
        for a,b,x,y in ((1,2,5,6),(3,4,7,8)):
            u.connect((a,0),(b,0));p=rng.choice((1,2));q=3-p if a==1 else p
            u.connect((a,p),(x,0));u.connect((b,q),(y,0))
        slots=[(a,p) for a in range(1,9) for p in (1,2) if (a,p) not in u.wires]
        for a in range(9,n+1):
            x=rng.choice(slots);slots.remove(x);u.connect(x,(a,0));slots.extend(((a,1),(a,2)))
        rng.shuffle(slots);bias=(0,1,-1)[i%3]
        while len(slots)>1:
            x=slots.pop();ys=[y for y in slots if sign(u.agents[x[0]],x[1])*sign(u.agents[y[0]],y[1])==bias] if bias else slots
            y=rng.choice(ys or slots);slots.remove(y);u.connect(x,y)
        assert not passive(u)[0];k=canon(u)
        if k in seen or len(k)!=1:continue
        seen.add(k);yield u

def fair(u,seed,limit=128,bound=96):
    v=clone(u);rng=random.Random(seed);trace=[];epochs=[];keys={};born=set();c=Counter();peak=len(v.agents);ever_passive=False
    while True:
        if mixed_cycle(v):status='growth';break
        ps=v.active_pairs()
        if not ps:status='terminal';break
        k=canon(v)
        if k in keys:status='return';break
        keys[k]=len(trace)
        if len(trace)>=limit or len(v.agents)>bound:status='budget';break
        rng.shuffle(ps);epochs.append(len(trace));stop=False
        for p in ps:
            old=set(v.agents);before=set(v.active_pairs());rule=v.rewrite(*p);trace.append(list(p));new=set(v.active_pairs())-(before-{p});ever_passive|=bool(passive(v)[0]);peak=max(peak,len(v.agents))
            if rule!='gamma-delta' and new and set(p)<=born:
                c['newborn_release']+=1;c['clean_release']+=not ever_passive and not mixed_cycle(v)
            born.update(set(v.agents)-old)
            if mixed_cycle(v):status='growth';stop=True;break
            if len(trace)>=limit or len(v.agents)>bound:status='budget';stop=True;break
        if stop:break
    growth=[]
    if status=='growth':
        w=clone(v);cy=mixed_cycle(w)
        for _ in range(8):cy,p=cycle_step(w,cy);growth.append(p)
    return dict(status=status,trace=trace,epochs=epochs,peak=peak,stats=dict(c),terminal=v.state(),growth_steps=growth,return_start=keys.get(canon(v)) if status=='return' else None)

def experiment():
    c=Counter();rows=[];h=Counter();selected=[]
    for n in (8,10,12,16,20,24):
        for u in generate(n,120,119100+n):
            c['generated']+=1
            if mixed_cycle(u):c['initial_growth']+=1;continue
            a,v=verify_ann(u,(1,2));b,w=verify_ann(u,(3,4));assert (5,6) in a['release'] and (7,8) in b['release']
            if a['cycle'] or b['cycle'] or passive(v)[0] or passive(w)[0]:c['unsafe_gate']+=1;continue
            v.rewrite(3,4);w.rewrite(1,2);assert v.agents==w.agents and v.wires==w.wires
            if mixed_cycle(v) or passive(v)[0]:c['unsafe_joint']+=1;continue
            c['qualified']+=1;z=fair(u,119200+len(rows));c[z['status']]+=1;c['native_steps']+=len(z['trace']);c['growth_steps']+=len(z['growth_steps']);c.update(z['stats']);h[n,z['status']]+=1
            q=verify_trace(u,z['trace'],119300+len(rows),orders=2,omissions=False);c['causal_events']+=q['stats']['events'];c['causal_reorders']+=q['stats']['reordered_events'];c['multi_parent']+=q['stats']['multi_parent'];rows.append(dict(n=n,initial=u.state(),path=z,causal=q))
            if z['stats'].get('clean_release') and len(selected)<24:selected.append(len(rows)-1)
        print(n,dict(c),flush=True)
    closures=[]
    # Prioritize genuinely reconstructed clean gates; fill with cycle-free roots.
    selected=(selected+[i for i in range(len(rows)) if i not in selected])[:24]
    for i in selected:
        r=rows[i];u=clone(r['initial']);z=window(u,limit=96,extra=6);c['window_'+z['status']]+=1;c['window_nodes']+=len(z['nodes']);c['window_options']+=z['stats']['options'];c['window_retained']+=z['stats']['retained'];closures.append(dict(index=i,window=z));print('closure',i,z['status'],flush=True)
    return dict(stats=dict(c),hist=[list(k)+[v] for k,v in sorted(h.items())],rows=rows,closures=closures)
if __name__=='__main__':
    z=experiment();write('g119_synthesis.json',z);print(z['stats'])
