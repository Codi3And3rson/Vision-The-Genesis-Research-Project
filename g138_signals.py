"""Native-born selector module: identical resource wiring, species-coded source."""
import json, itertools, random
from g137_inverse import clone,cut,wirelist,components,canon
from g135_identity import State

def module(row):
    root=clone(row['initial']);p,q=row['selector'];ends=[root.wires[(z,i)] for z in (p,q) for i in (1,2)]
    for x,y in wirelist(root):
        if x[0] in (p,q) or y[0] in (p,q):cut(root,x,y)
    del root.agents[p];del root.agents[q]
    a,b,c,d=ends;sp=row['symbol'];other='gamma' if sp=='delta' else 'delta'
    A=root.new_agent(other);B=root.new_agent(sp);X=root.new_agent(other);Y=root.new_agent(other)
    root.connect((A,0),(B,0));root.connect((A,1),(A,2));root.connect((B,1),(X,0));root.connect((B,2),(Y,0))
    for port,end in zip(((X,1),(X,2),(Y,1),(Y,2)),(c,a,d,b)):root.connect(port,end)
    root.validate();assert len(components(root))==1
    # Replay independent constructor first, then the new signal source. All later IDs must be resolved from actual births.
    u=clone(root);old_birth=row['initial']['next_id'];new_birth=u.next_id
    ren=lambda i:i if i<old_birth else new_birth+i-old_birth
    constructor=[tuple(sorted(ren(i) for i in pair)) for pair in row['sequence'][:3]]
    rules=[];pop=[len(u.agents)];comp=[len(components(u))]
    for pair in constructor:rules.append(u.rewrite(*pair));pop.append(len(u.agents));comp.append(len(components(u)))
    n=u.next_id;source=(A,B);rules.append(u.rewrite(*source));pop.append(len(u.agents));comp.append(len(components(u)))
    born=list(range(n,n+4));signal=tuple(born[:2] if sp=='delta' else born[2:]);helpers=born[2:] if sp=='delta' else born[:2];gates=[tuple(sorted((X,helpers[0]))),tuple(sorted((Y,helpers[1])))];assert all(t in u.active_pairs() for t in [signal,*gates]);assert all(u.agents[t]==sp for t in signal)
    for pair in [*gates,signal]:rules.append(u.rewrite(*pair));pop.append(len(u.agents));comp.append(len(components(u)))
    target=clone(row['output']);m={i:ren(i) for i in target.agents};assert u.agents=={m[i]:s for i,s in target.agents.items()};assert u.wires=={(m[i],j):(m[k],l) for (i,j),(k,l) in target.wires.items()};assert len(components(u))==2
    return dict(symbol=sp,initial=root.state(),sequence=constructor+[source,*gates,signal],rules=rules,populations=pop,components=comp,source=source,source_agents=[A,B,X,Y],signal=signal,helpers=gates,signal_births=born,output=u.state(),output_bound=row['output_bound'],root_upper_bound=row['output_bound']+10,recurrent_product_ceiling=row['recurrent_product_ceiling'])

def reference(r):
    s=State(r['initial']);events=[]
    for k,p in enumerate(r['sequence']):
        token=s.pair(p);events.append(token);s.step(tuple(p),('construction',k))
    return s,events

def delayed(r,rng,delay,steps=256):
    # Reference trace first, then continuation. Resolve all interactions by immutable event identities.
    y,events=reference(r);x=State(r['initial']);pending=dict(zip(events,range(len(events))));continuation=[];lookup={};stats={'before':0,'after':0,'completion':0};peak=len(x.u.agents)
    # Supply a fair reference continuation lazily. Execute random legal events and recover their identities.
    def extend():
        opts=y.active();assert opts
        # earliest surviving ID keeps every already-enabled interaction eventually serviced
        p=min(opts.values());t=y.pair(p);e=('post',len(continuation));assert t not in lookup;lookup[t]=e;continuation.append(t);y.step(p,e)
    for j in range(delay+len(events)):
        opts=x.active();assert opts
        avail=[t for t in opts if t in pending]
        t=rng.choice(list(opts) if j<delay else avail)
        if t in pending:e=('construction',pending.pop(t));stats['completion']+=1
        else:
            limit=0
            while t not in lookup:
                extend();limit+=1;assert limit<10000
            e=lookup[t];stats['before']+=1
        x.step(opts[t],e);peak=max(peak,len(x.u.agents));assert peak<=r['root_upper_bound']
        if not pending:break
    assert not pending
    # Reconcile to reference prefix using exact event tokens, not native allocation IDs.
    for t in continuation:
        e=lookup[t]
        if e not in x.done:x.step(x.active()[t],e)
    assert x.graph()==y.graph();stats['reconciled']=len(continuation)
    for j in range(steps):
        opts=x.active();assert opts; t=rng.choice(list(opts));e=('stress',j);x.step(opts[t],e);y.step(y.active()[t],e);assert x.graph()==y.graph();assert len(x.u.agents)<=r['output_bound'];stats['after']+=1;peak=max(peak,len(x.u.agents))
    stats['peak']=peak;return stats

def run():
    rng=random.Random(138001);rows=[]
    for choice in json.load(open('g137_selector.json'))['rows']:
        bs=[module(b) for b in choice['branches']];a,b=bs;assert a['initial']['wires']==b['initial']['wires'];assert {i for (i,s),(j,t) in zip(a['initial']['agents'],b['initial']['agents']) if s!=t}==set(a['source_agents'])
        for r in bs:
            r['trials']=[delayed(r,rng,d) for d in (0,8,32,64,128,256,512,1024)];print(choice['variant'],r['symbol'],r['populations'],r['root_upper_bound'],flush=True)
        rows.append(dict(variant=choice['variant'],branches=bs))
    return {'rows':rows}
if __name__=='__main__':json.dump(run(),open('g138_signals.json','w'),indent=2)
