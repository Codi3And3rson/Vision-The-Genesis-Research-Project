"""G-188: finite persistent-lineage capacity and new three-species roots."""
from g187_audit import lift
from g186_transducer import *
from g164_research import phase_states
from g184_research import random3,quote3

def period14():
    states,tr=phase_states();root=Universe.from_state(states[25]);v=Universe.from_state(root.state());trace=[]
    for p in tr[25:]:v.rewrite(*p);trace.append(list(p));assert len(components(v))==1
    lift(v,states[0],set(v.agents),tr[:25],trace)
    assert mapping(root,v) and not set(root.agents)&set(v.agents) and len(trace)==48
    return dict(initial=root.state(),trace=trace,final=v.state())

def cycle_certificate(root,trace,connected=False):
    u=Universe.from_state(root);old=set(u.agents);bounds=[len(old),len(old)];peak=1
    for p in trace:
        u.rewrite(*p);bounds=[min(bounds[0],len(u.agents)),max(bounds[1],len(u.agents))];peak=max(peak,len(components(u)))
    assert mapping(Universe.from_state(root),u) and not old&set(u.agents)
    if connected:assert peak==1
    return dict(length=len(trace),bounds=bounds,peak_components=peak,final=u.state())

def rank_certificates():
    d4=read('g064_results.json')['witnesses'][0];d14=period14();ds={'g064':(d4['initial'],d4['pairs']),'g174':(d14['initial'],d14['trace'])};dc={k:cycle_certificate(*v,connected=True) for k,v in ds.items()};rows=[]
    old=read('g187_coupling.json')['rows'];aud=read('g187_audit.json')['continuations']
    for i,(r,z) in enumerate(zip(old,aud)):
        P=Universe.from_state(r['baseline']);D=Universe.from_state(r['target']);u=Universe.from_state(r['final']);m=r['receivers'];assert len(components(u))==m+1
        assert mapping(P,component(u,set(r['parent']))) and all(mapping(D,component(u,set(ids))) for ids in r['outputs'])
        droot,dtrace=ds[r['label']];assert mapping(D,Universe.from_state(droot))
        # The inherited continuation runs each daughter first, then the unchanged parent.
        # Restrict its final trace to the isolated parent, retaining the actual birth-ID range.
        pt=z['trace'][z['daughter_steps']:];assert len(pt)==z['parent_steps'];p=component(u,set(r['parent']));oldids=set(p.agents)
        births=(set(sum(pt,[]))|set(z['parent']))-oldids;p.next_id=min(births);p.fuel=1000000;p.capacity=100000
        pc=cycle_certificate(p.state(),pt);v=Universe.from_state(pc['final']);expected=component(Universe.from_state(z['final']),set(z['parent']))
        assert v.agents==expected.agents and v.wires==expected.wires
        # Separate exact complete-turnover periods commute, so their concatenation
        # is a fair superperiod with m+1 components at its boundary.
        rows.append(dict(index=i,label=r['label'],receivers=m,rank=m+1,initial_population=len(r['initial']['agents']),construction_steps=len(r['trace']),parent_period=pc['length'],daughter_period=dc[r['label']]['length'],parent_peak_components=pc['peak_components'],initial=p.state(),trace=pt,final=pc['final'],superperiod=pc['length']+m*dc[r['label']]['length']))
        print('rank',i,m+1,rows[-1]['superperiod'],flush=True)
    return dict(daughter_cycles=dc,phase14=d14,rows=rows)

def roots6():
    seen=set();raw=0;rows=[];kinds=('gamma','delta','gamma','delta','epsilon','epsilon')
    ports=[(a,p) for a,s in enumerate(kinds,1) for p in range(ARITY[s]+1) if (a,p) not in ((1,0),(2,0))]
    for edges in matchings(ports,False):
        u=Universe(capacity=10000,fuel=1000000)
        for s in kinds:u.new_agent(s)
        u.connect((1,0),(2,0))
        for x,y in edges:u.connect(x,y)
        if len(rooted(u,1)[1])!=6:continue
        raw+=1;k=canon(u)
        if k not in seen:seen.add(k);rows.append(u)
    return raw,rows

def scan(root,rounds=16,popcap=96):
    u=Universe.from_state(root.state());hist={canon(u):0};trace=[];maxactive=1;maxparts=1;hits=[];peak=len(u.agents);status='round_cap';cycle=None;done=0;split=0;extinct=0
    for r in range(1,rounds+1):
        ps=u.active_pairs()
        if not ps:status='normal';break
        if len(u.agents)+2*len(ps)>popcap:status='population_cap';break
        for p in ps:
            oldparts=len(components(u));u.rewrite(*p);trace.append(list(p));peak=max(peak,len(u.agents));cs=components(u);newparts=len(cs);split+=max(0,newparts-oldparts);extinct+=max(0,oldparts-newparts);maxparts=max(maxparts,newparts)
            if newparts>1:
                active={a for pair in u.active_pairs() for a in pair};maxactive=max(maxactive,sum(bool(ids&active) for ids in cs))
                for ids in cs:
                    if len(ids)==len(root.agents) and mapping(root,component(u,ids)):
                        hits.append(dict(step=len(trace),parent=sorted(ids),others=[component(u,s).state() for s in cs if s!=ids]));break
        done=r
        if len(u.agents)<=32:
            k=canon(u)
            if k in hist:status='cycle';cycle=[hist[k],r];break
            hist[k]=r
    return dict(initial=root.state(),trace=trace,final=u.state(),rounds=done,peak=peak,status=status,cycle=cycle,max_active=maxactive,max_components=maxparts,splits=split,extinctions=extinct,hits=hits)

def screen():
    raw,roots=roots6();print('roots',raw,len(roots),flush=True);seen={canon(u) for u in roots};rng=random.Random(188002);samples=[]
    for n in (8,10,12):
        count=0
        while count<32:
            u=random3(n,rng)
            if set(u.agents.values())!=set(ARITY) or not any({u.agents[a],u.agents[b]}=={'gamma','delta'} for a,b in u.active_pairs()):continue
            k=canon(u)
            if k in seen:continue
            seen.add(k);samples.append(u);count+=1
    rows=[]
    for i,u in enumerate(roots+samples):
        rows.append(scan(u))
        if i%250==0:print('screen',i,flush=True)
    print('status',collections.Counter(x['status'] for x in rows),'hits',sum(len(x['hits']) for x in rows),flush=True)
    pool=[(i,r) for i,r in enumerate(rows) if r['status'] in ('round_cap','population_cap') and r['max_active']>=2];pool.sort(key=lambda z:(-z[1]['max_active'],-z[1]['splits'],z[1]['peak'],z[0]));target=Universe.from_state(read('g064_results.json')['witnesses'][0]['initial']);search=[]
    for i,r in pool[:24]:
        z=exhaustive(Universe.from_state(r['initial']),target,depth=8,cap=1200);search.append(dict(index=i,result=z));print('search',i,z['status'],z['stats'],flush=True)
    outputs={}
    for r in rows:
        for hit in r['hits']:
            for s in hit['others']:
                u=Universe.from_state(s);key=canon(u)
                if key not in outputs:outputs[key]=dict(initial=s,**classify(u,limit=80,popcap=128))
    return dict(raw=raw,exhaustive_roots=len(roots),sampled_roots=len(samples),rows=rows,selected=search,fragments=list(outputs.values()))

if __name__=='__main__':
    import sys
    task=sys.argv[1];z=rank_certificates() if task=='rank' else screen();open('g188_'+task+'.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
