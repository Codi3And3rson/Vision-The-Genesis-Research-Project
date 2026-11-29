"""Paired variable-selection test, and shared-pool held-out candidate selection."""
from g176_deficit import *

def run():
    rows=load('g176_results.json')['rows'];states,_=phase_states();D=clone(states[31]);D2=clone(states[25]);out=[];rng=random.Random(17602)
    for r in rows:
        P=clone(r['root']);T,_=product(P,D);C=Constraints(P,T,4);p=packing(C);a=optimize(C,80,p);b=optimize(C,80,p,'random',17602+r['index']);verify_witness(C,P,a);verify_witness(C,P,b)
        assert a==r['result'] or json.dumps(a)==json.dumps(r['result'])
        out.append(dict(family=r['family'],index=r['index'],guided=a,random=b))
    sel=[]
    for family in sorted({r['family'] for r in rows if r['family'].startswith('fresh-')}):
        pool=[r for r in rows if r['family']==family];base=rng.choice(pool);guide=min(pool,key=lambda r:(r['result']['upper']/r['result']['mass'],r['result']['lower']/r['result']['mass'],r['index']))
        for label,r in [('guided',guide),('random',base)]:
            P=clone(r['root']);T,_=product(P,D2);C=Constraints(P,T,6);z=optimize(C,80);verify_witness(C,P,z);e=C.solve(P,T,6,2000)
            sel.append(dict(family=family,method=label,index=r['index'],heldout=z,endpoint=e));print('heldout',family,label,r['index'],z['lower'],z['upper'],e['complete'],flush=True)
    z=dict(paired=out,selection=sel);save('g176_compare.json',z);return z
if __name__=='__main__':run()
