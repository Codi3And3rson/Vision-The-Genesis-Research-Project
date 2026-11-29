"""Three-way resource continuation catalogue. All transitions after preparation are native."""
import json,random
from collections import Counter
from g143_guard import clone,wires,cut,same,components
from g139_search import classify
from g123_routing import fixed_transducer
from g119_period import phase_graph
from g135_certify import extremum,instantiate
from g134_demo import mapped
from g106_flow import mixed_cycle,cycle_step
import networkx as nx
MATCHES=(((0,2),(1,3)),((0,3),(1,2)),((0,1),(2,3)))

def resource(choice):
    d=choice['branches'][0];u=clone(d['initial']);sel=d['selector'];f=[u.wires[x,i] for x in sel for i in (1,2)]
    for a,b in wires(u):
        if a[0] in sel or b[0] in sel:cut(u,a,b)
    for a in sel:del u.agents[a]
    u.validate();return u,f

def join(u,f,matching):
    v=clone(u)
    for a,b in matching:v.connect(f[a],f[b])
    v.validate();return v

def check_third(z):
    u=clone(z['initial']);ann=0
    for q in z['prefix']:
        ann+=u.agents[q[0]]==u.agents[q[1]];u.rewrite(*q)
    assert same(u,clone(z['entry']))
    w=dict(initial=z['entry'],trace=z['trace'],mapping=z['mapping']);tr=fixed_transducer(u,w['trace'],{int(a):b for a,b in w['mapping'].items()});g=phase_graph(tr);assert nx.is_strongly_connected(g)
    e={(a,b):d['lag'] for a,b,d in g.edges(data=True)};assert e=={(a,b):d for a,b,d in z['phase_edges']};weights=tr['weights'];hi=extremum(e,weights);lo=extremum(e,[-x for x in weights]);a,aseq=instantiate(w,hi['counts']);b,bseq=instantiate(w,lo['counts']);assert len(a.agents)==z['maximum'] and len(b.agents)==z['minimum']
    v=clone(u);mp={int(a):b for a,b in w['mapping'].items()};steps=0
    for _ in range(32):
        ren={a:a for a in u.agents} if _==0 else ren
        # replay a fresh period with the same phase mapping under native allocation
        old=clone(u)
        for p in w['trace']:
            n=v.next_id;m=old.next_id;v.rewrite(*[ren[x] for x in p]);old.rewrite(*p);ren.update(zip(range(m,old.next_id),range(n,v.next_id)));steps+=1
        ren={a:ren[b] for a,b in mp.items()};assert mapped(u,v,ren)
    return dict(annihilations=ann,root_upper_bound=z['maximum']+2*ann,max_certificate=hi,min_certificate=lo,maximum_attainment=aseq,minimum_attainment=bseq,replay_steps=steps,components=len(components(u)))

def main():
    choices=json.load(open('g137_selector.json'))['rows'];rows=[];safe=None
    for ch in choices:
        r,f=resource(ch);v=join(r,f,MATCHES[2]);zs=[]
        for seed in range(12 if ch['variant']==264 else 1):
            z=classify(clone(v),random.Random(144+seed),limit=96);zs.append(z)
        if ch['variant']==264:
            candidates=[z for z in zs if z['status']=='bounded'];assert candidates
            audited=[(z,check_third(z)) for z in candidates];z,a=min(audited,key=lambda x:(x[1]['root_upper_bound'],len(x[0]['prefix'])));safe=dict(certificate=z,audit=a,search_statuses=dict(Counter(x['status'] for x in zs)))
        else:
            z=zs[0];assert z['status']=='growth';u=clone(v)
            for q in z['prefix']:u.rewrite(*q)
            assert mixed_cycle(u);old=len(u.agents)
            for q in z['pump']:u.rewrite(*q)
            assert len(u.agents)==old+16 and mixed_cycle(u)
        rows.append(dict(variant=ch['variant'],third_status=z['status'],certificate=z,search_statuses=dict(Counter(x['status'] for x in zs))))
        print(ch['variant'],z['status'],len(z.get('prefix',[])),flush=True)
    assert safe;choice=next(c for c in choices if c['variant']==264);r,f=resource(choice);branches=[]
    for i,b in enumerate(choice['branches']):
        v=join(r,f,MATCHES[i]);initial=v.state();ann=0
        for q in b['sequence'][:3]:ann+=v.agents[q[0]]==v.agents[q[1]];v.rewrite(*q)
        assert same(v,clone(b['output']));branches.append(dict(index=i,matching=MATCHES[i],initial=initial,prefix=b['sequence'][:3],entry=v.state(),continuation_bound=b['output_bound'],root_bound=b['output_bound']+2*ann,recurrent_maximum=b['recurrent_product_ceiling'],prefix_annihilations=ann))
    z=safe['certificate'];a=safe['audit'];branches.append(dict(index=2,matching=MATCHES[2],initial=z['initial'],prefix=z['prefix'],entry=z['entry'],continuation_bound=z['maximum'],root_bound=a['root_upper_bound'],recurrent_maximum=z['maximum'],prefix_annihilations=a['annihilations']))
    json.dump(dict(resource=r.state(),ends=f,branches=branches,third=safe,survey=rows),open('g144_branches.json','w'),indent=2);print('bounds',[(b['root_bound'],b['recurrent_maximum']) for b in branches],flush=True)
if __name__=='__main__':main()
