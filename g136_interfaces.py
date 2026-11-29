"""Externally prepared interfaces; only native rewrites after initialization."""
import json,random,itertools
from g136_cores import components
from g135_identity import clone,canon,edge
from genesis_kernel import Universe
from g106_flow import mixed_cycle
from g110_passive import passive

def wirelist(u):return sorted(edge(a,b) for a,b in u.wires.items() if a<b)
def cut(u,x,y):assert u.wires.pop(x)==y and u.wires.pop(y)==x

def gate(u,ends,species):
    # ends [x,c,y,d]; delta joins x-y,c-d; gamma joins x-d,c-y.
    a=u.new_agent(species);b=u.new_agent(species);u.connect((a,0),(b,0))
    for p,q in zip([(a,1),(a,2),(b,1),(b,2)],ends):u.connect(p,q)
    u.validate();return (a,b)

def combine(a,b):
    u=Universe(capacity=8192,fuel=1000000);groups=[]
    for v in (a,b):
        m={x:u.new_agent(s) for x,s in sorted(v.agents.items())}
        for (x,p),(y,q) in wirelist(v):u.connect((m[x],p),(m[y],q))
        groups.append(set(m.values()))
    return u,groups

def gate_trial(root,gatepair,target,upper,rng,delay):
    u=clone(root);v=clone(target);peak=len(u.agents);prefix=[]
    for _ in range(delay):
        assert gatepair in u.active_pairs();opts=[p for p in u.active_pairs() if p!=gatepair]
        if not opts:break
        p=rng.choice(opts);assert p in v.active_pairs();u.rewrite(*p);v.rewrite(*p);prefix.append(p);peak=max(peak,len(u.agents));assert peak<=upper+2
    assert gatepair in u.active_pairs();u.rewrite(*gatepair)
    assert (u.agents,u.wires,u.next_id)==(v.agents,v.wires,v.next_id)
    return u,prefix,peak

def run():
    rng=random.Random(136002);cores=json.load(open('g136_cores.json'))['rows'];rows=[];selectors=[]
    for i,j in itertools.combinations_with_replacement(range(len(cores)),2):
        a,b=cores[i],cores[j];start,groups=combine(clone(a['min_state']),clone(b['min_state']));base=clone(start)
        wa=[w for w in wirelist(start) if w[0][0] in groups[0]];wb=[w for w in wirelist(start) if w[0][0] in groups[1]]
        assert wa and wb and len(components(start))==2
        choices=rng.sample(list(itertools.product(wa,wb)),4)
        for (x,y),(c,d) in choices:
            for sp in ('gamma','delta'):
                u=clone(base);cut(u,x,y);cut(u,c,d);ends=(x,c,y,d) if sp=='delta' else (x,c,d,y);p=gate(u,ends,sp);initial=u.state();assert len(components(u))==1
                target=clone(base);target.next_id=u.next_id;upper=a['maximum']+b['maximum'];after,prefix,peak=gate_trial(u,p,target,upper,rng,rng.randrange(33));assert len(components(after))==2
                # Label component membership after the gate, then verify every new birth stays within its component.
                membership={x:k for k,g in enumerate(components(after)) for x in g};counts=[0,0];observed=len(after.agents)
                for _ in range(128):
                    ps=after.active_pairs();assert ps;pair=rng.choice(ps);k=membership[pair[0]];assert membership[pair[1]]==k;n=after.next_id;after.rewrite(*pair)
                    for z in pair:del membership[z]
                    for z in range(n,after.next_id):membership[z]=k
                    assert all(membership[x[0]]==membership[y[0]] for x,y in after.wires.items());counts[k]+=1;observed=max(observed,len(after.agents));assert observed<=upper
                rows.append(dict(pair=[a['id'],b['id']],species=sp,cuts=[[x,y],[c,d]],initial=initial,gate=p,delayed_prefix=prefix,pre_gate_peak=peak,post_gate_steps=counts,post_gate_peak=observed,product_maximum=upper,root_upper_bound=upper+2))
        print('fission',a['id'],b['id'],flush=True)
    seed=json.load(open('g134_seed.json'));parent=clone(seed['witness']['initial']);catalog=json.load(open('g135_rewire.json'))['rows'];mut=json.load(open('g135_mutants.json'))['rows'];bounds={r['index']:r for r in json.load(open('g135_mutant_verify.json'))['rows']}
    for r in mut:
        idx=r['index'];row=catalog[idx];(x,y),(c,d)=[tuple(map(tuple,w)) for w in row['cut']];joins={edge(*map(tuple,w)) for w in row['join']}
        # Orient second original edge so gamma switches to the desired mutant.
        if {edge(x,d),edge(c,y)}!=joins:c,d=d,c
        assert {edge(x,d),edge(c,y)}==joins
        ss=[]
        for sp in ('delta','gamma'):
            u=clone(parent);cut(u,x,y);cut(u,c,d);p=gate(u,(x,c,y,d),sp);initial=u.state();assert len(components(u))==1
            target=clone(parent if sp=='delta' else r['initial']);target.next_id=u.next_id;upper=76 if sp=='delta' else bounds[idx]['root_upper_bound'];v=clone(u);v.rewrite(*p);assert (v.agents,v.wires)==(target.agents,target.wires)
            trials=[]
            for i in range(16):
                a,prefix,peak=gate_trial(u,p,target,upper,rng,i*2);post_peak=len(a.agents)
                for _ in range(256):
                    ps=a.active_pairs();assert ps; a.rewrite(*rng.choice(ps));post_peak=max(post_peak,len(a.agents));assert post_peak<=upper
                trials.append(dict(prefix=prefix,pre_peak=peak,post_peak=post_peak,post_steps=256))
            ss.append(dict(symbol=sp,initial=initial,gate=p,output=target.state(),root_upper_bound=upper+2,recurrent_ceiling=76 if sp=='delta' else bounds[idx]['entry_maximum'],trials=trials))
        a,b=ss;assert a['initial']['wires']==b['initial']['wires'];assert {x for (x,s),(y,t) in zip(a['initial']['agents'],b['initial']['agents']) if s!=t}==set(a['gate']);assert a['recurrent_ceiling']!=b['recurrent_ceiling'];selectors.append(dict(index=idx,variants=ss));print('selector',idx,flush=True)
    return dict(fission=rows,selectors=selectors)
if __name__=='__main__':json.dump(run(),open('g136_interfaces.json','w'),indent=2)
