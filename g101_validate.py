"""Independent verification of native recurrence, inverse coverage and growth."""
from g101_mutations import *
from g064_recurrence import matchings
from pathlib import Path

def read(f):return json.load(open(f))
def files(prefix):return [r for f in sorted(Path('.').glob(prefix+'*.json')) for r in read(f)]
def jsonable(x):return json.loads(json.dumps(x))
def check_period(s,w,c):
    t=fresh(s);u=fresh(s);root=canon(t);f=freeports(t);rs=[];hits=[];peak=len(u.agents)
    for i,p in enumerate(w['pairs'],1):
        assert tuple(p) in u.active_pairs();rs.append(u.rewrite(*p));assert freeports(u)==f;peak=max(peak,len(u.agents));c['period_rewrites']+=1
        if canon(u)==root:hits.append(i)
    assert hits==[w['length']] and peak==w['peak'] and rs==w['rules']
    assert verify_mapping(t,u,{int(a):b for a,b in w['mapping'].items()})
    assert u.state()==w['terminal'];c['periods']+=1

def check_growth(s,cl,c,rng):
    initial=s
    for a in cl['phases']:s=audit_phase(s,a,c,rng)
    assert s==cl['terminal'] and cl['status']==cl['phases'][-1]['status'];assert cl['status'] in ('normal_form','directed_growth','one_color_pump')
    c['classifications']+=1

def validation():
    c=Counter();rng=random.Random(101101);es=sorted(files('g101_exact_'),key=lambda r:r['index']);ms=sorted(files('g101_mutations_'),key=lambda r:r['index']);assert [r['index'] for r in es]==list(range(84));assert [r['index'] for r in ms]==list(range(48));rows=[]
    for i,(g,s) in enumerate(targets()):
        r=es[i];assert r['group']==g and canon(fresh(s))==canon(fresh(r['initial']));c['targets_reproduced']+=1
        for w in r['returns']:check_period(r['initial'],w,c)
        cl=classify(r['initial'],cap=64,steps=160,phases=32)
        if cl['status'] in ('normal_form','directed_growth','one_color_pump'):check_growth(r['initial'],cl,c,rng)
        else:c['unresolved_classifications']+=1
        rows.append(dict(index=i,group=g,classification=cl))
    for r,a in zip(ms,candidates(),strict=True):
        assert all(r[k]==jsonable(v) for k,v in a.items());c['mutations_reproduced']+=1
        u=fresh(r['predecessor']);assert u.rewrite(*r['pair'])=='gamma-delta';assert canon(u)==canon(fresh(r['target']));c['inverse_mutations_replayed']+=1
        for w in r['search']['returns']:check_period(r['search']['initial'],w,c)
        check_growth(fresh(r['target']).state(),r['classification'],c,rng)
        if r['search']['returns']:
            cl=r['closure'];assert cl['status']=='growth';v=Universe.from_state(r['predecessor']);v.capacity=34;v.fuel=1000000
            for x in cl['trace']:assert native_step(v,tuple(x['pair']))==x;c['closure_prefix_rewrites']+=1
            assert v.state()==cl['terminal'];v.capacity=256;v.fuel=1000000;cy=directed_cycle(v);assert cy;start=len(v.agents);k=len(cy)
            for _ in range(8):cy,log=round_step(v,cy);c['closure_growth_rewrites']+=len(log)
            assert len(v.agents)==start+16*k;c['closure_growth_witnesses']+=1
    return dict(counts=dict(c),targets=rows)

def small_edges():
    seen=set();c=Counter();rng=random.Random(101222)
    def check(u):
        k=canon(u)
        if k in seen:return
        seen.add(k);c['graphs']+=1
        for p in u.active_pairs():
            v=fork(u);r=v.rewrite(*p);loss=freeports(u)-freeports(v);assert loss in (0,2,4)
            if r not in ('gamma-gamma','delta-delta'):assert loss==0
            c['native_edges']+=1;c['rule_'+r]+=1;c['free_loss_'+str(loss)]+=1
            if loss or r not in ('gamma-delta','gamma-gamma','delta-delta'):continue
            it=((a,b,'commutation') for a,b in inverse_comm(v)) if r=='gamma-delta' else ann_complete(v)
            for x,q,m in it:
                if canon(x)!=k:continue
                w=fork(x);assert w.rewrite(*q)==r and canon(w)==canon(v);c['inverse_'+m]+=1;break
            else:raise AssertionError((r,u.state(),v.state()))
    for n in (2,3):
        for kinds in product(('gamma','delta','epsilon'),repeat=n):
            ports=[(a,p) for a,k in enumerate(kinds,1) for p in range(ARITY[k]+1) if (a,p) not in ((1,0),(2,0))]
            for es in matchings(ports,True):
                u=Universe(capacity=256,fuel=1000000)
                for k in kinds:u.new_agent(k)
                u.connect((1,0),(2,0))
                for a,b in es:u.connect(a,b)
                check(u)
    c['exhaustive_graphs']=c['graphs']
    for _ in range(400):
        n=rng.randrange(4,9);u=Universe(capacity=256,fuel=1000000)
        for _ in range(n):u.new_agent(rng.choice(('gamma','delta','epsilon')))
        u.connect((1,0),(2,0));ports=[(a,p) for a,k in u.agents.items() for p in range(ARITY[k]+1) if (a,p) not in u.wires];rng.shuffle(ports)
        for _ in range(rng.randrange(len(ports)//2+1)):u.connect(ports.pop(),ports.pop())
        check(u)
    c['sampled_graphs']=c['graphs']-c['exhaustive_graphs'];return dict(c)

if __name__=='__main__':
    import sys
    if sys.argv[1]=='small':r=small_edges()
    else:r=validation()
    json.dump(r,open('g101_validation_'+sys.argv[1]+'.json','w'),separators=(',',':'));print(r.get('counts',r),flush=True)
