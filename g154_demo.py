"""Standard-library independent replay of G154 native witnesses."""
import json,collections
from pathlib import Path
from genesis_kernel import Universe
from g143_guard import components,clone,wires
from g064_recurrence import canon
ROOT=Path(__file__).resolve().parent

def load(name):return json.loads((ROOT/name).read_text())
def replay(root,trace,final=None,bound=None):
    u=Universe.from_state(root);peak=len(u.agents);hist=collections.Counter()
    assert set(u.agents.values())<= {'gamma','delta'}
    for q in trace:
        assert tuple(q) in u.active_pairs();hist[u.rewrite(*q)]+=1;peak=max(peak,len(u.agents))
        if bound is not None:assert len(u.agents)<=bound
    if final is not None:assert u.state()==final
    return u,peak,hist

def cascade_replay(r,t):
    u=clone(r['root']);p=clone(r['projection']);pending={tuple(q) for s in r['stages'] for q in s['taps']+s['relays']};dep={tuple(q):{tuple(d) for d in ds} for q,ds in r['dependencies']};done=set();groups=[set(s['parent_ids']) for s in r['stages']]+[set(r['resource_ids'])];owner={a:i for i,g in enumerate(groups) for a in g};peak=len(u.agents);counts=[collections.Counter() for g in groups]
    assert set(u.agents.values())<= {'gamma','delta'}
    for q in t['trace']:
        q=tuple(q);n=u.next_id;rule=u.rewrite(*q);peak=max(peak,len(u.agents));assert len(u.agents)<=r['bound']
        if q in pending:
            assert dep[q]<=done and rule=='delta-delta';pending.remove(q);done.add(q)
        else:
            i=owner[q[0]];assert owner[q[1]]==i and q in p.active_pairs();p.next_id=n;assert p.rewrite(*q)==rule;counts[i][rule]+=1
            for a in q:del owner[a];groups[i].remove(a)
            for a in range(n,u.next_id):owner[a]=i;groups[i].add(a)
        assert len(u.agents)==len(p.agents)+2*len(pending)
    assert not pending and not any(groups[:-1]) and u.agents==p.agents and u.wires==p.wires and u.state()==t['output'] and peak==t['peak']
    assert all(h==s['normalization']['hist'] for h,s in zip(counts,r['stages']))
    return dict(stages=len(r['stages']),steps=len(t['trace']),peak=peak,bound=r['bound'],resource_ceiling=r['resource_recurrent_ceiling'],retiring_agents=0,remaining_agents=len(u.agents),complete=t['finish'])

def main():
    f=load('g154_fold.json')['erasure'][0];u,peak,_=replay(f['root'],f['trace'],f['final']);assert not u.agents and peak==f['peak']
    r=load('g154_renewal.json')['renewal'][0];v,pk,_=replay(r['root'],r['trace'],r['final']);assert canon(v)==canon(clone(r['root'])) and pk==r['peak']
    cs=load('g154_cascade.json')['rows'];rows=[cascade_replay(x,x['trials'][0]) for x in cs if x['kind']=='matched_copy' and len(x['stages'])==6]
    print(json.dumps(dict(reflected_retirement=dict(native_steps=f['native_steps'],peak=peak,remaining=0),binary_renewal=dict(cycles=r['cycles'],native_steps=r['native_steps'],peak=pk,final=len(v.agents)),six_stage_cascades=rows),indent=2))
if __name__=='__main__':main()
