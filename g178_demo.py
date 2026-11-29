"""Replay stored certificates and regenerate bounded decisions."""
from g178_motifs import *

def norm(x):return json.loads(json.dumps(x))
def demo(full=False):
    rows=load('g178_results.json')['rows'];targeted=load('g178_targeted.json')['rows'];stats=collections.Counter();states,tr=phase_states();D=clone(states[31]);seen=set()
    for i,(r,t) in enumerate(zip(rows,targeted)):
        P=clone(r['root']);T=clone(r['target']);q=tuple(r['q']);K=r['K'];assert r['label']==t['label'] and len(components(P))==1 and canon(P) not in seen;seen.add(canon(P));assert canon(product(P,D)[0])==canon(T) and quota(P,T,K)==q
        if 'seed_root' in r:
            u,counts,k=ledger_trace(clone(r['seed_root']),r['seed_trace']);assert u.state()==P.state() and counts==(3,0,0) and k==0;stats['fresh_seed_steps']+=3
        a=Constraints(P,T,K).solve(P,T,K,2000);assert norm(a)==r['endpoint'] and a['complete'] and not a['witness'];stats['endpoint_regenerations']+=1
        for policy,z in list(r['policies'].items())+[('motif',t['result'])]:
            assert z['forward_complete'] and not z['complete'] and not z['witnesses'];assert len(z['backward_layers'])-2<sum(q)-z['split'];assert z['backward_layers'][-1]==0
            if full:assert norm(fixed(P,T,q,K,z['seed'],z['width'],z['samples'],z['split'],policy))==z
            stats['policy_cases']+=1;stats['recorded_inverse_checks']+=z['stats']['native_inverse_checks'];stats['recorded_targeted_inverses']+=z['stats'].get('targeted_inverses',0)
    evidence=load('g178_audit.json');assert norm(bound_audit())==evidence;stats['bound_audit_steps']=evidence['stats']['native_steps']
    for r in evidence['controls']:
        a,b=r['window'];P=clone(states[a]);T=clone(states[b]);v,q,k=ledger_trace(P,r['witness']['trace']);assert list(q)==r['q'] and k==r['K'] and v.state()==r['witness']['final'] and canon(v)==canon(T);stats['positive_controls']+=1;stats['positive_steps']+=len(r['witness']['trace'])
    audit_result=audit();assert audit_result==load('g178_motif_audit.json');stats['local_descriptions_audited']=audit_result['descriptions_audited'];stats['motif_descriptions_identified']=audit_result['motif_descriptions'];return dict(stats=dict(stats),full_search_regeneration=full,exact_reproduction=False)
if __name__=='__main__':
    import sys
    print(json.dumps(demo('--full' in sys.argv),indent=2))
