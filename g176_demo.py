"""Recompute G-176 decisions from stored roots, replay native upper witnesses."""
from g176_ledger import *

def norm(x):return json.loads(json.dumps(x))
def demo():
    rows=load('g176_results.json')['rows'];c=load('g176_compare.json');led=load('g176_ledger.json');states,_=phase_states();st=collections.Counter();pool={};metrics={g:collections.Counter() for g in ('guided','random')}
    for r,p,l in zip(rows,c['paired'],led['rows']):
        assert (r['family'],r['index'])==(p['family'],p['index'])==(l['family'],l['index']);P=clone(r['root']);T,_=product(P,clone(states[r['phase']]));C=Constraints(P,T,r['K']);pack=packing(C)
        for g in ('guided','random'):
            z=optimize(C,80,pack,g,17602+r['index']);assert norm(z)==p[g];verify_witness(C,P,z);m=metrics[g];m['lower']+=z['lower'];m['upper']+=z['upper'];m['exact']+=z['exact'];m['nodes']+=z['stats'].get('nodes',0)
        assert p['guided']==r['result'];assert norm(C.solve(P,T,r['K'],2000))==r['endpoint'];z=ledger(C,r['K'],100,pack);assert norm(z)==l['result'];check(C,P,r['K'],z);st['ledger_'+z['status']]+=1;st['primary_endpoints']+=1;pool[r['family'],r['index']]=r
    for r in c['selection']:
        P=clone(pool[r['family'],r['index']]['root']);T,_=product(P,clone(states[25]));C=Constraints(P,T,6);z=optimize(C,80);assert norm(z)==r['heldout'];verify_witness(C,P,z);assert norm(C.solve(P,T,6,2000))==r['endpoint'];st['heldout_endpoints']+=1
    a=audit();assert norm(a)==load('g176_audit.json')['rows'];st['relaxed_audits']=len(a);st['native_ideal_checks']=sum(x['ideals'] for x in a)
    for r in led['audits']:
        R=clone(r['root']);T=clone(r['target']);C=Constraints(R,T,r['K']);z=ledger(C,r['K'],3000);assert norm(z)==r['result'];check(C,R,r['K'],z);assert z['status']=='no_ledger' if r['expected'] is None else z['status']=='exact' and z['upper']==r['expected'];st['ledger_audits']+=1
    return dict(stats=dict(st),paired={g:dict(m) for g,m in metrics.items()},returning_constructor=False)
def quick():
    rows=load('g176_results.json')['rows'];c=load('g176_compare.json');l=load('g176_ledger.json');states,_=phase_states();pool={};st=collections.Counter()
    def witness(R,T,K,z,exact=False):
        q=quota(R,T,K);h,_=quota_wave(R,q);u,tr,_=h.replay(R,z['mask']);s=signatures(u);d=signatures(T);assert all(a<=b for a,b in zip(h.counts(z['mask']),q));assert sum(max(0,v-s[k]) for k,v in d.items())==z['upper'];st['native_witnesses']+=1;st['native_steps']+=len(tr)
        if exact:assert h.counts(z['mask'])==q and len(tr)+phi(R)-phi(u)==4*K
    for r,p in zip(rows,c['paired']):
        R=clone(r['root']);T,_=product(R,clone(states[r['phase']]));pool[r['family'],r['index']]=r
        for g in ('guided','random'):witness(R,T,r['K'],p[g])
        assert r['endpoint']['complete'] and not r['endpoint']['witness'];st['stored_primary_negative']+=1
    for r in c['selection']:
        R=clone(pool[r['family'],r['index']]['root']);T,_=product(R,clone(states[25]));witness(R,T,6,r['heldout']);assert r['endpoint']['complete'] and not r['endpoint']['witness'];st['stored_heldout_negative']+=1
    for r in load('g176_audit.json')['rows']:
        R=clone(r['root']);T=clone(r['target']);witness(R,T,r['K'],r['result'])
    for r in l['audits']:
        if r['result']['mask'] is not None:
            R=clone(r['root']);T=clone(r['target']);witness(R,T,r['K'],r['result'],True)
    return dict(stats=dict(st),mode='native upper-witness replay; stored negative statuses not regenerated',returning_constructor=False)
if __name__=='__main__':
    import sys
    print(json.dumps(demo() if '--full' in sys.argv else quick(),indent=2))
