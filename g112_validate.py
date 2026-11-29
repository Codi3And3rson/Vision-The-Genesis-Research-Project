"""Independent full native replay, batch controls and minimum-size trap."""
from g112_exchange import *
from g112_macro import free

def minimal_trap():
    u=Universe(capacity=8192,fuel=1000000)
    for k in ('delta','delta','gamma','gamma','gamma'):u.new_agent(k)
    for a,b in [((1,0),(2,0)),((3,0),(4,0)),((1,1),(5,0)),((2,1),(3,1)),((4,2),(5,1))]:u.connect(a,b)
    ps=[(1,2),(3,4)];assert not passive(u)[0] and all(defect(u)[0]);assert all(local_predict(u,p)[0]==0 for p in ps)
    v,f,loss=batch_check(u,ps);assert f=={5} and v.wires[5,0]==(5,1)
    return dict(initial=u.state(),pairs=ps,terminal=v.state(),passive=sorted(f),loss=loss)

def mixed_ann_trap():
    u=Universe(capacity=8192,fuel=1000000)
    for k in ('delta','delta','gamma','delta'):u.new_agent(k)
    for a,b in [((1,0),(2,0)),((3,0),(4,0)),((1,1),(3,1)),((3,2),(4,2)),((4,1),(1,2))]:u.connect(a,b)
    ps=[(1,2),(3,4)];assert not passive(u)[0] and all(local_predict(u,p)[0]==0 for p in ps)
    a=clone(u);b=clone(u)
    for p in ps:a.rewrite(*p)
    for p in reversed(ps):b.rewrite(*p)
    f=passive(a)[0];assert len(f)==2 and canon(a)==canon(b) and len(passive(b)[0])==2
    return dict(initial=u.state(),pairs=ps,terminal=a.state(),passive=sorted(f))

def replay():
    c=Counter();examples={};rows=read('g112_target.json')['rows']
    for i,r in enumerate(rows):
        u=clone(r['initial']);v=clone(u);v.rewrite(1,2);m=transfer(u,(1,2),v);assert [[list(p),x] for p,x in sorted(m.items())]==r['transfer'];assert not passive(v)[0];c['transfers']+=1
        if len(r['receivers'])==2:
            a=clone(v);b=clone(v)
            for p in r['receivers']:a.rewrite(*p);assert not passive(a)[0];c['coupled_native_steps']+=1
            for p in reversed(r['receivers']):b.rewrite(*p);assert not passive(b)[0];c['coupled_native_steps']+=1
            assert canon(a)==canon(b);c['coupled_sequences']+=1
        # Replay independently without removing the passive population.
        z=clone(u);weight=0;peak=len(z.agents);rec=r['classification']
        for p,w,rule in rec['trace']:
            assert z.rewrite(*p)==rule;weight+=w;peak=max(peak,len(z.agents));assert len(passive(z)[0])==weight;c['classification_steps']+=1
        core,f,_=core_forest(z);assert canon(core)==canon(clone(rec['terminal'])) and peak==rec['peak']
        if rec['status']=='terminal':assert not z.active_pairs()
        elif rec['status']=='flow_growth':
            cy=mixed_cycle(z);assert cy;n=len(z.agents)
            for _ in range(8):cy,p=cycle_step(z,cy);c['growth_steps']+=1
            assert len(z.agents)==n+16
        else:raise AssertionError(rec['status'])
        c[rec['status']]+=1
        # Check simultaneous residual interactions with all individually zero options.
        for s in (u,v):
            ps=[p for p in s.active_pairs() if local_predict(s,p)[0]==0]
            for a,b in combinations(ps,2):
                x=clone(s);y=clone(s)
                x.rewrite(*a);x.rewrite(*b);y.rewrite(*b);y.rewrite(*a);assert canon(x)==canon(y)
                typ=sum(s.agents[p[0]]!=s.agents[p[1]] for p in (a,b));f=passive(x)[0];assert len(f)==len(passive(y)[0]);c[f'batch_{typ}_mixed']+=1;c[f'batch_{typ}_positive']+=bool(f)
                if typ==2:assert not f
                elif typ==1 and f:examples.setdefault('mixed_ann_trap',dict(initial=s.state(),pairs=[a,b],terminal=x.state(),passive=sorted(f)))
    c['roots']=len(rows);return dict(stats=dict(c),minimal_trap=minimal_trap(),mixed_ann_trap=mixed_ann_trap(),examples=examples)

def controls():
    c=Counter();rows=[]
    for i,r in enumerate(read('g112_target.json')['rows']):
        if i%37:continue
        u=clone(r['initial']);q=quotient(u,limit=48,bound=20);status=q['status'];c['roots']+=1;c[status]+=1;b=None
        if status=='bounded_terminal':
            assert r['classification']['status']=='terminal';b=full(u,limit=256,bound=64);assert b is not None and b['peak']==q['peak'];c['peak_matches']+=1
        if status=='passive_growth':assert r['classification']['status']=='flow_growth'
        if status=='bounded_active':raise AssertionError('new recurrence candidate')
        rows.append(dict(index=i,initial=u.state(),quotient={k:v for k,v in q.items() if k not in ('quotient','arcs')},full=b))
    return dict(stats=dict(c),rows=rows)

if __name__=='__main__':
    import sys
    mode=sys.argv[1];r={'replay':replay,'controls':controls}[mode]();write('g112_'+mode+'.json',r);print(mode,r['stats'],flush=True)
