"""Independent native completion of precursor projection and replay audit."""
import json,collections
from pathlib import Path
from g155_demo import load,replay,birth,convergence,sub
from g143_guard import clone,components
from g064_recurrence import verify_mapping,mapping
from g095_cycle_growth import directed_cycle
from g155_follow import catalogue,signature

def complete(u,src,hp,labels):
    v=clone(u);labels=labels.copy();hp=set(hp);steps=0
    for p,m in sorted(src.items()):
        n=v.next_id;assert v.rewrite(*p)=='gamma-delta';o=0 if m['species']=='delta' else 2;labels.update(zip((n+o,n+o+1),m['target']));hp.update(tuple(sorted((a,n+2-o+i))) for i,a in enumerate(m['helpers']));steps+=1
    for q in sorted(hp):assert v.rewrite(*q) in ('gamma-gamma','delta-delta');steps+=1
    return v,labels,steps

def birth_trial(r,t):
    u=clone(r['root']);v=clone(r['target']);src={tuple(m['source']):m for m in r['modules']};hp=set();labels={};stats=collections.Counter();peak=len(u.agents)
    for j,q in enumerate(t['trace']):
        q=tuple(q);n=u.next_id;special=q in src or q in hp;rule=u.rewrite(*q);peak=max(peak,len(u.agents));assert peak<=r['bound']
        if q in src:
            m=src.pop(q);o=0 if m['species']=='delta' else 2;assert rule=='gamma-delta';labels.update(zip((n+o,n+o+1),m['target']));hp.update(tuple(sorted((a,n+2-o+i))) for i,a in enumerate(m['helpers']))
        elif q in hp:hp.remove(q);assert rule in ('gamma-gamma','delta-delta')
        else:
            p=tuple(sorted(labels.pop(a) for a in q));nv=v.next_id;assert v.rewrite(*p)==rule;labels.update(zip(range(n,u.next_id),range(nv,v.next_id)));stats['ordinary']+=1
        assert len(u.agents)==len(v.agents)+2*len(src)+2*len(hp)
        if special or j%8==0 or j==len(t['trace'])-1:
            z,m,k=complete(u,src,hp,labels);assert verify_mapping(z,v,m);stats['native_projection_comparisons']+=1;stats['completion_rewrites']+=k
    assert not src and not hp and u.state()==t['final'] and peak==t['peak'] and len(components(u))==2;assert not set(u.agents)&set(clone(r['root']).agents)
    return stats

def main():
    stats=collections.Counter();z=load('g155_birth.json')['rows']
    for r in z:
        a=birth(r);stats['birth_witnesses']+=1;stats['birth_rewrites']+=a['construction_steps'];stats['attainment_rewrites']+=a['attainment_steps']
        for t in r['trials']:stats.update(birth_trial(r,t));stats['birth_trials']+=1
    for r in load('g155_reconverge.json')['rows']:
        for t in r['trials']:
            a=convergence(r,t);stats['reconvergence_trials']+=1;stats['reconvergence_rewrites']+=a['prefix_steps']+a['completion_steps']
    cat,_=catalogue();s=load('g155_search.json')['witnesses'];f=load('g155_follow.json')['rows']
    for r in f:
        x=s[r['search_index']];u,_,_=replay(x['root'],x['trace'],x['final']);cs=components(u);assert {frozenset(g) for g in cs}=={frozenset(a for a,_ in c['initial']['agents']) for c in r['children']};stats['split_replays']+=1;stats['split_rewrites']+=len(x['trace'])
        for c in r['children']:
            a=c['classification'];v,_,_=replay(c['initial'],a['trace'],a['state']);w,_,_=replay(c['initial'],c['continuation'],c['final']);stats['child_replays']+=1;stats['child_rewrites']+=len(c['continuation'])
            if a['kind']=='certified_core':
                t=clone(a['target']);assert verify_mapping(v,t,{int(k):val for k,val in a['mapping'].items()});assert any(id==a['id'] and t.state()==z for id,z in cat[signature(t)][__import__('g064_recurrence').canon(t)]);stats['certified_core_matches']+=1
            elif a['kind']=='mixed_cycle':assert directed_cycle(v);stats['growth_cycle_matches']+=1
            elif a['kind']=='inactive':assert not v.active_pairs();stats['inactive_matches']+=1
    Path('g155_verify.json').write_text(json.dumps(dict(stats=dict(stats)),indent=2)+'\n');print(stats,flush=True)
if __name__=='__main__':main()
