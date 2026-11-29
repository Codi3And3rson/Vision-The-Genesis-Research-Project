"""Portable G-172 replay. --full regenerates all searches in a working copy."""
from g172_reach import *
from g172_abstract import native_templates,closure,star

def norm(x):return json.loads(json.dumps(x))
def collect():
    z=load('g172_results.json');e=load('g172_extended.json');a=load('g172_abstract.json');b=load('g172_audit.json');roots={r['label']:r for r in load('g168_repair.json')['rows']};states,_=phase_states();known=certified()
    checks=0;witnesses=0
    for r in z['repair']:
        R=clone(roots[r['label']]['remainder']);P=clone(roots[r['label']]['root']);C=Constraints(R,P,r['max_K']);base=quota(R,P,0)
        assert tuple(r['base'])==base
        for t in r['rows']:
            key=freeze(t['signature']);m=minimum_budget(C,key,base);assert (None if m is None else m[0])==t['min_K'];assert (None if m is None else m[1])==t['min_events'];checks+=1
        for w in r['witnesses']:
            u,q,k=ledger_trace(R,w['trace']);assert u.agents==clone(w['final']).agents and u.wires==clone(w['final']).wires and signatures(u)[freeze(w['signature'])]>0;assert all(a<=b for a,b in zip(q,quota(R,P,w['min_K'])));assert k<=w['min_K'];witnesses+=1
        assert any(t['min_K'] is None for t in r['rows'])
    for i in z['phase_indices']:assert canon(clone(states[i])) in known
    for r in z['redesign']:
        for t in r['selected']:
            root=roots[r['label']];u=clone(root['root'])
            for p in root['split_trace'][:t['prefix']]:u.rewrite(*p)
            assert u.state()==t['root'] and len(components(u))==1
    def summary(rows):
        all_s=[s for r in rows for s in r['solves']];return dict(cases=len(all_s),negative=sum(s['complete'] and not s['witness'] for s in all_s),capped=sum(not s['complete'] and not s['witness'] for s in all_s),witnesses=sum(bool(s['witness']) for s in all_s),nodes=sum(s['stats']['nodes'] for s in all_s),max_nodes=max(s['stats']['nodes'] for s in all_s))
    return dict(repair=summary(z['repair']),integrated=summary(z['integrated']+e['integrated']),redesign=summary([x for r in z['redesign'] for x in r['selected']]+e['redesign']),screened=sum(len(r['screen']) for r in z['redesign']),screen_passed=sum(not x['rank'][0] for r in z['redesign'] for x in r['screen']),old_missing=sum(len(r['old_missing']) for r in z['repair']),signature_minima_rechecked=checks,new_signature_witnesses=witnesses,still_missing=sum(t['min_K'] is None for r in z['repair'] for t in r['rows']),phase_indices=z['phase_indices'],native_templates=a['native_templates'],abstract_wire_rules=z['template_count'],abstract_star_rules=a['unique_star_templates'],abstract_controls_proper_star_sets=sum(r['history'][-1]<432 for r in a['audits']),permanently_excluded_repair_signatures=sum(len(r['excluded']) for r in a['repairs']),audit=b['stats'])
def demo(full=False):
    if full:
        import g172_reach,g172_abstract,g172_audit,g172_extend
        for module,file in [(g172_reach,'g172_results.json'),(g172_abstract,'g172_abstract.json'),(g172_audit,'g172_audit.json'),(g172_extend,'g172_extended.json')]:
            expected=load(file);actual=module.run();assert norm(actual)==expected,file
    return collect()
if __name__=='__main__':
    import sys
    print(json.dumps(demo('--full' in sys.argv),indent=2))
