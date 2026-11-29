"""Standard-library native replay and exact all-born lineage verification."""
import json,collections
from pathlib import Path
from genesis_kernel import Universe
from g143_guard import clone,components
from g064_recurrence import verify_mapping,canon
ROOT=Path(__file__).resolve().parent

def load(n):return json.loads((ROOT/n).read_text())
def sub(u,ids):
    v=clone(u);v.agents={a:s for a,s in u.agents.items() if a in ids};v.wires={p:q for p,q in u.wires.items() if p[0] in ids and q[0] in ids};v.validate();return v

def replay(root,trace,final=None,bound=None):
    u=clone(root);peak=len(u.agents);counts=collections.Counter()
    for p in trace:
        assert tuple(p) in u.active_pairs();counts[u.rewrite(*p)]+=1;peak=max(peak,len(u.agents));assert bound is None or peak<=bound
    if final is not None:assert u.state()==final
    return u,peak,counts

def birth(r):
    root=clone(r['root']);u=clone(root);assert len(components(u))==1;by_source={tuple(b['source']):b for b in r['births']};m={};h=collections.Counter();peak=len(u.agents)
    for q in r['trace']:
        q=tuple(q);n=u.next_id;rule=u.rewrite(*q);h[rule]+=1;peak=max(peak,len(u.agents))
        if q in by_source:
            b=by_source[q];assert rule=='gamma-delta';assert set(b['newborn'])<=set(range(n,u.next_id));assert len(set(u.agents[x] for x in b['newborn']))==1;m.update(zip(b['targets'],b['newborn']))
    assert u.state()==r['final'] and len(components(u))==2 and not set(u.agents)&set(root.agents);assert verify_mapping(clone(r['target']),u,m);assert peak==r['peak'];assert h['gamma-delta']==len(r['modules']);assert h['gamma-gamma']+h['delta-delta']==2*len(r['modules'])
    p0,p1=map(set,r['parts']);cross=sum((a in p0)!=(b in p0) for a,b in (x['targets'] for x in r['births']));assert cross==r['cross_births'];assert {frozenset(m[x] for x in p) for p in (p0,p1)}==set(map(frozenset,components(u)))
    v,mp,_=replay(u,r['max_trace'],r['max_state'],r['bound']);assert len(v.agents)==r['product_maximum'] and len(components(v))==2
    return dict(pair=r['pair'],initial=len(root.agents),births=h['gamma-delta'],cross_births=cross,construction_steps=len(r['trace']),remaining_original_agents=0,daughter_sizes=sorted(map(len,components(u))),attainment_steps=len(r['max_trace']),attained_product_maximum=len(v.agents),construction_peak=peak,certified_root_bound=r['bound'])

def convergence(r,t):
    w=r['witness'];u,p,_=replay(w['initial'],t['prefix'],t['prefix_state']);v,pk,_=replay(u,t['completion'],t['final']);assert max(p,pk)==t['peak'];assert verify_mapping(clone(w['initial']),v,{int(a):b for a,b in t['mapping'].items()});assert len(components(v))==1
    return dict(group=r['group'],id=r['id'],gain=r['gain'],prefix_steps=len(t['prefix']),completion_steps=len(t['completion']),reference_periods=t['periods'],peak=t['peak'],exact_return=True)

def main():
    z=load('g155_birth.json')['rows'];r=next(x for x in z if x['pair']==['264','264']);a=birth(r)
    for t in r['trials']:
        v,peak,_=replay(r['root'],t['trace'],t['final'],r['bound']);assert peak==t['peak'] and len(components(v))==2
    rs=load('g155_reconverge.json')['rows'];x=next(w for w in rs if w['gain'] and any(t['mode']=='pump' for t in w['trials']));b=convergence(x,next(t for t in x['trials'] if t['mode']=='pump'))
    s=collections.Counter()
    for q in load('g155_search.json')['stats'].values():s.update(q)
    print(json.dumps(dict(all_born_fission=a,positive_growth_reconvergence=b,search=dict(roots=s['roots'],trajectories=s['trials'],native_steps=s['steps'],first_splits=s['split_trials'],exact_returning_parent_matches=s['self_embedding']),productive_self_embedding_verified=False),indent=2))
if __name__=='__main__':main()
