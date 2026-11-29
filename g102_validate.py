"""Independent replay of saved G102 witnesses and structural diamond checks."""
from g102_transport import *
from itertools import product
from g064_recurrence import matchings
from g093_feedback import variable_audit
from g086_cleanup import audit as service_audit

def jsonable(x):return json.loads(json.dumps(x))
def paths(s,ps):
    u=fresh(s)
    for p in ps:assert tuple(sorted(p)) in u.active_pairs();u.rewrite(*p)
    return u

def witnesses():
    c=Counter();rows=read('g102_results.json')+read('g102_controls.json');assert len(rows)==75
    gen=list(new_targets());assert len(gen)==48
    for r in rows:
        a=r['search'];s=a['initial'];u=fresh(s);z=r['closure']
        if 'source' in r:
            assert r['source']==jsonable(gen[r['index']]);q=r['source'];v=paths(q['source'],[q['pair']]);assert canon(v)==canon(u);assert not screen(u) and not screen(fresh(q['source']));c['generated_new_targets']+=1
        else:c['inherited_controls']+=1
        assert a['inverse']['verified_predecessors']==sum(a['inverse'].get(k,0) for k in ('retained_records','pump_cycle','pump_catalogue','population_omitted'))
        for w in a['inverse_examples']:
            p=fresh(w['state']);v=paths(w['state'],[w['pair']]);assert canon(v)==canon(fresh(w['target']));replay_cert(p,w['witness'],4);c['inverse_sample_witnesses']+=1
        for w in a['counterexamples']:
            v=paths(s,w['prefix']);assert canon(v)==canon(fresh(w['terminal']));c['forward_sample_prefix_rewrites']+=len(w['prefix'])
            if w['witness']:replay_cert(v,w['witness'],4);c['forward_sample_growth']+=1
            else:assert not v.active_pairs();c['forward_sample_normal']+=1
        v=paths(s,z['prefix']);assert canon(v)==canon(fresh(z['terminal']));c['closure_prefix_rewrites']+=len(z['prefix'])
        if z['status']=='normal_form':assert not v.active_pairs();c['terminating']+=1
        elif z.get('witness'):replay_cert(v,z['witness'],8);c['growth']+=1
        else:
            assert r['index']==38 and 'source' in r and z['status']=='state_bound'
            p=read('g102_refine38_proof.json');assert canon(fresh(p['initial']))==canon(u);v=paths(s,p['prefix']);assert canon(v)==canon(fresh(p['terminal']));assert replay_cert(v,p['witness'],8)==p['increment']==8
            c['growth']+=1;c['refined']+=1;c['closure_prefix_rewrites']+=len(p['prefix'])
    return dict(c)

def transport_validation():
    c=Counter()
    for file in ('g102_transport.json','g102_hidden.json','g102_reverse_witness.json'):
        for r in read(file)['rows']:
            if file=='g102_transport.json':a=r;s=r['initial'];p=r['other'];seq=r['pairs']
            elif file=='g102_hidden.json':a=r['transport'];s=r['initial'];p=r['pair'];seq=r['sequence']
            else:a=r['transport'];s=r['predecessor'];p=r['pair'];seq=r['sequence']
            expected=transport(s,p,seq)
            assert all(jsonable(v)==a[k] for k,v in expected.items())
            # Independently replay both concrete traces, not just the transport algorithm.
            u=paths(s,seq);v=paths(s,a['alternative_prefix']);assert canon(u)==canon(fresh(a['original_end'])) and canon(v)==canon(fresh(a['alternative_end']));assert len(v.agents)>=len(u.agents)-2
            if file!='g102_transport.json':
                target=paths(s,[p]);assert canon(target)==canon(fresh(r['target']));assert screen(target) is None
            c[file]+=1;c['source_rewrites']+=len(seq);c['transported_rewrites']+=len(a['alternative_prefix']);c['diamonds']+=a['counts'].get('diamonds',0)
    return dict(c)

def diamonds():
    c=Counter()
    for kinds in product(('gamma','delta','epsilon'),repeat=4):
        ports=[(i,j) for i,k in enumerate(kinds,1) for j in range(1,ARITY[k]+1)]
        for es in matchings(ports,True):
            u=Universe(capacity=16,fuel=10)
            for k in kinds:u.new_agent(k)
            u.connect((1,0),(2,0));u.connect((3,0),(4,0))
            for a,b in es:u.connect(a,b)
            a,b=fork(u),fork(u);r=a.rewrite(1,2);s=b.rewrite(3,4);assert (3,4) in a.active_pairs() and (1,2) in b.active_pairs()
            assert a.rewrite(3,4)==s and b.rewrite(1,2)==r;assert canon(a)==canon(b)
            c['diamonds']+=1;c['rule_combinations:'+','.join(sorted([r,s]))]+=1
    return dict(c)

if __name__=='__main__':
    import sys
    mode=sys.argv[1];f={'witnesses':witnesses,'transport':transport_validation,'diamonds':diamonds}[mode];d=f();write('g102_validation_'+mode+'.json',d);print(d,flush=True)
