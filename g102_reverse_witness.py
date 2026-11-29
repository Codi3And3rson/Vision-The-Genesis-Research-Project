from g102_transport import *
def run():
    out=[];c=Counter()
    for i,r in enumerate(read('g102_hidden.json')['rows']):
        u=fresh(r['initial']);v=fresh(r['target'])
        if 'epsilon' in u.agents.values() or freeports(u)!=freeports(v):c['outside_binary_grammar']+=1;continue
        rev,ic=full_inverse(v);k=canon(u);assert k in rev
        pred,p,mode=rev[k];w=screen(pred);assert w
        assert screen(v) is None
        seq=concrete_growth(pred,w,4);a=transport(pred.state(),p,seq)
        # Verify actual synthesized predecessor is a valid native route to exact target.
        z=fork(pred);z.rewrite(*p);assert canon(z)==canon(v)
        assert len(a['alternative_end']['agents'])>=len(a['original_end']['agents'])-2
        c['recovered']+=1;c['verified_predecessors']+=len(rev);c['transported_steps']+=a['counts']['original_steps']
        out.append(dict(index=i,target=v.state(),predecessor=pred.state(),pair=p,mode=mode,witness=w,sequence=seq,transport=a))
    return dict(stats=dict(c),rows=out)
if __name__=='__main__':
    x=run();write('g102_reverse_witness.json',x);print(x['stats'])
