"""Reproduce the G089 connected resource and component isolation experiments."""
import json
from pathlib import Path
from itertools import product
from collections import Counter
from math import factorial
from random import Random
from g089_metabolism import *
ROOT=Path(__file__).resolve().parent

def experiment():
    pure=[];mixed=[];docks=[];large=[]
    for n in range(1,7):
        for t in shapes(n):
            a=audit(t);a['poset_orders']=delta_orders(t)
            assert a['terminal_orders']==a['poset_orders'] and a['incorrect']==a['bounded_orders']==0 and a['peak']==3*n+1
            pure.append(a)
    for n in range(1,4):
        for t in shapes(n):
            for leaves in product(LEAVES,repeat=n+1):
                if all(x=='F' for x in leaves):continue
                x=fill(t,leaves);a=audit(x);a['poset_orders']=delta_orders(x);assert a['incorrect']==a['bounded_orders']==0 and a['terminal_orders']==a['poset_orders']>0
                mixed.append(a)
    r=Random(8901)
    for n in (1,2,3,5,7):
        t=random_tree(n,r,True);a=audit(t,docks=True);a['poset_orders']=delta_orders(t);assert a['incorrect']==a['bounded_orders']==0 and a['terminal_orders']==a['poset_orders'];docks.append(a)
    # Distinct seeded resource trees, not tailored to the seed beyond the grammar and root wire.
    for n in (7,15,31,63,127):
        for typ,t in [('balanced',balanced((n+1).bit_length()-1)),('random_delta',random_tree(n,r)),('random_mixed',random_tree(n,r,True))]:
            runs=[schedule(t,mode,8902+i,trace=(n==7 and i==0)) for i,mode in enumerate(['cleanup_first','cleanup_last']+['random']*8)]
            assert all(x['rewrites']==2*stats(t)['D']+2*stats(t)['E']+stats(t)['G'] for x in runs)
            if typ!='random_mixed':
                assert runs[0]['peak']==n+3 and runs[1]['peak']==3*n+1
            large.append(dict(n=n,kind=typ,tree=t,composition=dict(stats(t)),runs=runs))
    t=balanced(3);u,labs,_=build(t,connected=False);assert not u.active_pairs();disconnected=dict(initial=u.state(),components=[sorted(x) for x in components(u)],active_pairs=u.active_pairs(),unchanged=True)
    control=dict(disconnected=disconnected,capacity=audit(t,capacity=10),fuel=audit(t,fuel=13),literal=audit(balanced(2),literal=True),literal_mixed=audit(('D',('D','E','F'),'G'),literal=True))
    assert control['capacity']['bounded_orders'] and control['capacity']['terminal_orders'] and control['fuel']['bounded_orders'] and not control['fuel']['terminal_orders']
    assert control['literal']['terminal_orders']==audit(balanced(2))['terminal_orders']
    assert control['literal_mixed']['terminal_orders']==audit(('D',('D','E','F'),'G'))['terminal_orders']
    from g086_cleanup import audit as service_audit
    service=[]
    for n in (1,2,4,8,16):
        a=service_audit(n);service.append({k:v for k,v in a.items() if k not in ('initial','examples','roles','trace','terminal','records')})
    return dict(objective='G-089',pure=pure,mixed=mixed,docks=docks,large=large,controls=control,isolation=isolation_trials(),inherited_service=service,runtime_host_graph_edits=0)

def summarize(d):
    for k in ('pure','mixed','docks'):
        v=d[k];print(k,len(v),'states',sum(x['states'] for x in v),'paths',sum(x['terminal_orders'] for x in v),'early_contexts',sum(x['early_activation_contexts'] for x in v),'extinction',sum(x['expected_loops']==0 for x in v))
    print('large',len(d['large']),sum(len(x['runs']) for x in d['large']),'runs',sum(y['rewrites'] for x in d['large'] for y in x['runs']),'rewrites')
    print('isolation',d['isolation'])
    print('controls',{k:v for k,v in d['controls'].items() if k!='disconnected'})
    print('service',[(a.get('n'),a.get('counts'),a.get('states')) for a in d['inherited_service']])
if __name__=='__main__':
    d=experiment();(ROOT/'g089_results.json').write_text(json.dumps(d,indent=2)+'\n');summarize(d)
