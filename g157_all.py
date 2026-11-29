"""Directed coverage of every admitted retained inverse partition."""
from g157_directed import *
from g156_lineage import admissible

def run():
    rng=random.Random(157091);r=load('g136_cores.json')['rows'][2];d=clone(r['min_state']);rows=[];total=collections.Counter();examples={};noncontradictions=[]
    for row in load('g157_264.json')['rows']:
        M=row['M'];c=collections.Counter();parts=[]
        assert len(row['examples'])==row['stats']['admitted']
        for i,part in enumerate(row['examples']):
            p=collections.Counter()
            for j in range(50):
                order,a,dm=allocation(d,part,M,rng);assert admissible(d,dm,order,a);st,ev,m,o=build(order,a);out={x:o[s] for x,s in dm.items()};res=solve(st,ev,m,out,d);status=res['status'];assert alt_solve(st,ev,m,out,d)==status or {status,alt_solve(st,ev,m,out,d)}<={'contradiction_cross','contradiction_daughter'};p[status]+=1;p.update(res['stats']);p['independent_rechecks']+=1;examples.setdefault(status,dict(M=M,partition=i,order=order,assign=a,daughter_slots=dm,result=res))
                if not status.startswith('contradiction'):noncontradictions.append(dict(M=M,partition=i,order=order,assign=a,daughter_slots=dm,result=res))
            c.update(p);parts.append(dict(partition=i,stats=dict(p)))
        total.update(c);rows.append(dict(M=M,partitions=len(parts),stats=dict(c),rows=parts));print(M,dict(c),flush=True)
    return dict(stats=dict(total),rows=rows,examples=examples,noncontradictions=noncontradictions)
if __name__=='__main__':dump('g157_all.json',run())
