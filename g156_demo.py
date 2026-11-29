"""Standard-library demonstration of G-156 constraints and native controls."""
import json,collections
from pathlib import Path
from g156_skeleton import clone,daughter_groups,exact_partition,load,build,solve
from g156_lineage import frontier
from g156_bounds_verify import independent_bound,audit_trace
from g156_verify import extract

def demo():
    rows=[]
    for r in load('g136_cores.json')['rows']:
        d=clone(r['min_state']);groups=daughter_groups(d);minimum,part,_=exact_partition(d,groups);z=frontier(d,groups);q=independent_bound(d);assert (z['minimum_mixed'],z['minimum_events'])==(q['minimum_mixed'],q['minimum_events']);rows.append(dict(id=r['id'],birth_groups=minimum,minimum_mixed=z['minimum_mixed'],minimum_events=z['minimum_events']))
    r=next(x for x in load('g155_reconverge.json')['rows'] if x['group']=='g134');u,st,ev,m,w=extract(r['witness']);z=solve(st,ev,m,{},None,pin=u);assert z['status']=='native_witness';v=clone(z['initial'])
    for p in z['trace']:v.rewrite(*p)
    assert v.state()==z['final']
    stats=collections.Counter();b=next(r for r in load('g155_birth.json')['rows'] if r['pair']==['264','264']);audit_trace(b['root'],b['trace'],b['final'],stats)
    c=load('g156_skeleton.json')['examples']['contradiction_principal'];s=c['spec'];a={k:list(map(tuple,v)) for k,v in s['assign'].items()};st,ev,m,o=build(s['order'],a);d=clone(next(r['min_state'] for r in load('g136_cores.json')['rows'] if r['id']==c['parent']));dm={int(x):o[tuple(y)] for x,y in s['daughter_slots'].items()};r=solve(st,ev,m,dm,d);assert r==c['result']
    return dict(bounds=rows,native_recurrence_control=dict(status=z['status'],period=len(z['trace']),population=len(u.agents),daughter_count=0),native_fission_control=dict(stats),rejected_skeleton=r,productive_emitter_found=False)
if __name__=='__main__':print(json.dumps(demo(),indent=2))
