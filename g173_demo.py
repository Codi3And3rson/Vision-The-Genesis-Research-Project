"""Replay primary exclusion certificates and native positive controls."""
from g173_compat import *

def norm(x):return json.loads(json.dumps(x))
def collect(recheck=True):
    z=load('g173_results.json');a=load('g173_alternate.json')['rows'];audit=load('g173_audit.json');roots={r['label']:r for r in load('g168_repair.json')['rows']};states,_=phase_states();out={}
    for cat,rows in [('redesign',z['redesign']),('higher',z['higher']),('alternate',a)]:
        st=collections.Counter()
        for x in rows:
            R=clone(roots[x['label']]['root']);tr=x['trace'] if cat=='alternate' else roots[x['label']]['split_trace'][:x['prefix']]
            for p in tr:R.rewrite(*p)
            if cat!='higher':assert R.state()==x['root']
            assert len(components(R))==1
            D=clone(states[x.get('phase',31)]);T,_=product(R,D);st['cases']+=1;st['propagation_passed']+=x['root_propagation_passed'];st['compatibility_excluded']+=x['excluded_by_compatibility']
            full=[s['full'] for s in x['single']];allq=full+x['pairs']+x['joint'];bad=[t for t in allq if t['status']=='excluded'];assert bool(bad)==x['excluded_by_compatibility']
            for q in x['single']:
                st['one_reachable']+=q['one']['status']=='reachable';st['multiplicity_excluded']+=q['one']['status']=='reachable' and q['full']['status']=='excluded'
            for label,group in [('single',full),('pair',x['pairs']),('joint',x['joint'])]:
                for t in group:st[label+'_'+t['status']]+=1;st['nodes']+=t['stats']['nodes']
            pairs={frozenset((freeze(k),v) for k,v in t['demands']):t['status'] for t in x['pairs']}
            for t in x['joint']:
                if t['status']=='excluded' and all(pairs.get(frozenset((freeze(k),v) for k,v in pp))=='reachable' for pp in itertools.combinations(t['demands'],2)):st['strict_higher_order_exclusions']+=1
            if bad:
                st['closed_negative']+=1
                if recheck:
                    C=Constraints(R,T,x['K']);A=Compatibility(C);b=bad[0];assert norm(A.check({freeze(k):v for k,v in b['demands']}))==b
                    pos=next((t for t in allq if t['status']=='reachable'),None)
                    if pos:replay(C,R,pos);st['positive_replays']+=1
                    st['exclusion_rechecks']+=1
            else:
                s=x['solve'];assert s is not None
                if s['complete'] and not s['witness']:st['closed_negative']+=1
                elif s['witness']:st['productive_witnesses']+=1
                else:st['endpoint_capped']+=1
                st['full_solver_cases']+=1;st['full_solver_nodes']+=s['stats']['nodes']
                if recheck:assert norm(solve(R,T,x['K'],1500))==s
        out[cat]=dict(st)
    return dict(results=out,audit=audit['stats'],new_phases=z['phases'])
if __name__=='__main__':
    import sys
    if '--full' in sys.argv:
        import g173_experiment,g173_alternate,g173_audit
        for module,file in [(g173_experiment,'g173_results.json'),(g173_alternate,'g173_alternate.json'),(g173_audit,'g173_audit.json')]:
            expected=load(file);assert norm(module.run())==expected,file
    print(json.dumps(collect(),indent=2))
