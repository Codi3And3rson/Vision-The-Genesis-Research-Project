"""Regenerate G-175 decisions, verify stored native certificates (standard library)."""
from g175_research import *
def norm(x):return json.loads(json.dumps(x))
def demo():
    states,_=phase_states();D=clone(states[31]);st=collections.Counter();metrics={g:collections.Counter() for g in ('guided','baseline')}
    for a,r,e in zip(load('g174_design.json')['rows'],load('g175_results.json')['rows'],load('g175_evaluate.json')['rows']):
        assert a['label']==r['label']==e['label'];bank=[dict(core=dict(demands=a['base_core']))]
        def check_core(b):
            P=clone(a['candidates'][b['index']]['root']);T,_=product(P,D);C=Constraints(P,T,4);A=Compatibility(C);z=b['learned'];assert z and z['minimal'];d=demands(z['core']);assert A.check(d,CAP)['status']=='excluded'
            for key in sorted(d):
                x=dict(d);x[key]-=1
                if not x[key]:del x[key]
                q=A.check(x,CAP);assert q['status']=='reachable';replay(C,P,q);st['relaxations']+=1
            st['minimal_cores']+=1;bank.append(z)
        def check_score(C,P,b):
            z,d=score(C,bank);assert norm(z)==b['score'] and norm(list(d.items()))==b['probe'];st['score_'+z['status']]+=1
            if z['status']=='exact':replay(C,P,z['witness'])
        def check_endpoint(C,P,T,k,z):
            s=C.solve(P,T,k,10000);assert norm(s)==z;st['endpoint_'+outcome(s)]+=1;st['endpoint_nodes']+=s['stats']['nodes']
        for b in r['training']:
            if b['learned']:check_core(b)
        assert set(b['index'] for b in r['heldout'])==set(range(len(a['candidates'])))-set(a['selected'])
        assert r['guided']==[b['index'] for b in sorted(r['heldout'],key=rank)[:2]]
        for b,h in zip(r['heldout'],e['heldout']):
            assert b['index']==h['index'];P=clone(a['candidates'][b['index']]['root']);T,_=product(P,D);C=Constraints(P,T,4);check_score(C,P,b);check_endpoint(C,P,T,4,b['endpoint']);st['heldout']+=1
            z=deficit(Compatibility(C),{freeze(k):v for k,v in e['panel']},30,600);assert norm(z)==h['score'];assert z['status']=='exact';replay(C,P,z['witness']);passed=C.propagate(0,0,collections.Counter()) is not None;assert passed==h['propagated'];st['independent_panel']+=1
            for g,m in metrics.items():
                if b['index'] in r[g]:
                    m['selected']+=1;m['probe_zero']+=b['score'].get('deficit')==0;m['panel_zero']+=z['deficit']==0;m['propagation_pass']+=passed;m['endpoint_witness']+=bool(b['endpoint']['witness']);m['endpoint_nodes']+=b['endpoint']['stats']['nodes']
        st['selection_overlap']+=len(set(r['guided'])&set(r['baseline']))
        for b in r['learned']:
            if b['learned']:check_core(b)
        for b,x in zip(r['new'],e['extra']):
            P=clone(a['candidates'][b['parent']]['root']);assert b['parent']==x['parent'] and b['parent'] in r['guided']
            for p in b['trace']:P.rewrite(*p);assert len(components(P))==1
            assert P.state()==b['root'];T,_=product(P,D);C=Constraints(P,T,4);check_score(C,P,b);check_endpoint(C,P,T,4,b['endpoint']);st['new_phases']+=1
            for t in x['tests']:
                T,_=product(P,clone(states[t['phase']]));C=Constraints(P,T,t['K']);check_endpoint(C,P,T,t['K'],t['endpoint']);st['additional_endpoints']+=1
    return dict(stats=dict(st),comparison={g:dict(m) for g,m in metrics.items()},returning_constructor=False)
if __name__=='__main__':print(json.dumps(demo(),indent=2))
