from g176_deficit import *
from g159_search import random_root

def run():
    states,_=phase_states();D=clone(states[31]);rows=[];seen=set();rng=random.Random(176)
    for n in (6,8,12,16,20,24):
        for a in range(4):
            while True:
                P=random_root(rng,n);P.capacity=10000
                if len(components(P))==1 and canon(P) not in seen:break
            seen.add(canon(P));T,_=product(P,D);C=Constraints(P,T,4);z=optimize(C,80);verify_witness(C,P,z)
            ep=C.solve(P,T,4,2000)
            rows.append(dict(family=f'fresh-{n}',index=a,root=P.state(),K=4,phase=31,result=z,endpoint=ep));print(n,a,C.n,z['lower'],z['upper'],ep['complete'],flush=True)
            save('g176_results.json',dict(rows=rows))
    for r in load('g175_results.json')['rows']:
        for i,b in enumerate(r['new'][:2]):
            P=clone(b['root']);T,_=product(P,D);C=Constraints(P,T,4);z=optimize(C,80);verify_witness(C,P,z);ep=C.solve(P,T,4,2000)
            rows.append(dict(family=r['label'],index=i,root=P.state(),K=4,phase=31,result=z,endpoint=ep));print(r['label'],i,C.n,z['lower'],z['upper'],ep['complete'],flush=True)
            save('g176_results.json',dict(rows=rows))
    return rows
if __name__=='__main__':run()
