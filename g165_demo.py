"""Replay stored witnesses and independently rerun local/causal audits."""
from g165_causal import *

def demo():
    z=load('g165_results.json');deep=load('g165_deep.json')['rows'];f=collections.Counter();b=collections.Counter();counts=collections.Counter()
    for r in z['rows']+deep:
        P=clone(r['root']);T=clone(r['target']);q=tuple(r['quota']);K=r['K'];assert r['complete']==(r['forward_complete'] and r['backward_complete'])
        f.update(r['forward']);b.update(r['backward']);counts['cases']+=1;counts['complete']+=r['complete'];counts['positive']+=bool(r['matches']);counts['closed_negative']+=r['complete'] and not r['matches'];counts['meetings']+=r['matches']
        if r['matches']:
            assert len(r['witnesses'])==1
            w=r['witnesses'][0];u,c,k=ledger_trace(P,w['trace']);assert u.state()==w['final'] and canon(u)==canon(T) and c==q and k==K
            counts['witness_events']+=len(w['trace'])
        else:assert not r['witnesses']
        if r.get('label','').startswith('exact_product'):
            assert not r['complete'] and r['backward_complete'] and len(r['forward_layers'])-1<r['split'];counts['unresolved_products']+=1
    assert diamonds()==z['diamond'] and filter_audit()==z['filter_audit']
    a=load('g165_causal.json');assert sleep_audit()==a['sleep'] and json.loads(json.dumps(fair_audit()))==a['fair'];s=collections.Counter();t=collections.Counter()
    for r in a['sleep']:s.update(r['raw']);t.update(r['reduced'])
    return dict(search=dict(counts,forward=dict(f),backward=dict(b)),diamonds=z['diamond'],inverse_filter=z['filter_audit'],causal_reduction=dict(roots=len(a['sleep']),raw=dict(s),reduced=dict(t),endpoint_incidences=sum(r['unique'] for r in a['sleep'])),fair_cycle=dict(period=a['fair']['period_length'],initial_agents=a['fair']['initial_agents'],turnover=a['fair']['turnover'],trials=len(a['fair']['rows']),prefix_events=sum(len(r['prefix']) for r in a['fair']['rows']),residual_events=sum(r['residual_events'] for r in a['fair']['rows']),max_periods=max(r['periods'] for r in a['fair']['rows'])),exact_returning_constructor=False)
if __name__=='__main__':print(json.dumps(demo(),indent=2))
