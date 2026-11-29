"""Standard-library native reproduction: renewable constructor and relay motif."""
import json
from pathlib import Path
from g143_guard import clone
from g134_demo import mapped,reference
from g153_recycle import run
from g153_postpone import postpone
ROOT=Path(__file__).resolve().parent

def replay_motif(row,cycles=3):
    # Independent reconstruction of the random frontier from the inherited period.
    w=row['base_witness'];ev,_=reference(dict(witness=w,initial_population=len(w['initial']['agents'])),max([0]+[e[0] for e in row['base_prefix']])+1);u=clone(w['initial']);live={('initial',a):a for a in u.agents}
    for k,j in row['base_prefix']:
        x,y=ev[k,j];q=tuple(sorted((live.pop(tuple(x)),live.pop(tuple(y)))));n=u.next_id;u.rewrite(*q);live.update({('birth',k,j,i):a for i,a in enumerate(range(n,u.next_id))})
    root=clone(row['initial']);assert mapped(root,u,{a:a for a in root.agents});u=clone(root);template=clone(root);births=[]
    for q in row['trace']:
        n=template.next_id;template.rewrite(*q);births.append(list(range(n,template.next_id)))
    mp={int(a):b for a,b in row['mapping'].items()};assert mapped(root,template,mp)
    ids={a:a for a in root.agents};peak=len(u.agents);turnover=0;steps=0
    # Independently inspect actual source-to-relay principal connections.
    pairs=[tuple(q) for m in row['motifs'] for q in (m[0],*m[1])];assert [tuple(q) for q in row['trace'][:len(pairs)]]==pairs
    for _ in range(cycles):
        ps=[tuple(sorted(ids[a] for a in q)) for q in pairs];old={a for q in ps for a in q}
        assert len(old)==row['selected_agents']
        for j,ab in enumerate(row['trace']):
            q=tuple(sorted(ids[a] for a in ab));n=u.next_id
            if j<len(ps) and j%3==0:
                a,b=q;sp=u.agents[a];ports=((1,1),(2,2)) if sp=='delta' else ((1,2),(2,1));rel=[]
                for x,y in ports:
                    p,r=u.wires[a,x],u.wires[b,y];assert p[1]==r[1]==0 and u.agents[p[0]]==u.agents[r[0]];rel.append(tuple(sorted((p[0],r[0]))))
                assert set(rel)==set(ps[j+1:j+3]);assert not set(rel)&set(u.active_pairs())
            u.rewrite(*q);ids.update(zip(births[j],range(n,u.next_id)));peak=max(peak,len(u.agents));steps+=1
            if j<len(ps) and j%3==0:assert set(ps[j+1:j+3])<=set(u.active_pairs())
        ids={a:ids[b] for a,b in mp.items()};assert mapped(root,u,ids) and not old&set(u.agents);turnover+=len(old)
    return dict(cycles=cycles,steps=steps,peak=peak,selected_agent_turnovers=turnover)

def main():
    z=json.loads((ROOT/'g153_motifs.json').read_text());a=z['all_delta'];r=run(1,1);out=dict(constructor=dict(orientation=r['orientation'],renewal_cycles=r['cycles'],steps=r['native_steps'],delayed_peak=r['peak'],restored_population=len(r['final']['agents'])),bounded_relay=dict(group=a['group'],id=a['id'],selected_agents=a['selected_agents'],**replay_motif(a,8)))
    d=json.loads((ROOT/'g152_cascade.json').read_text());row=next(r for r in d['rows'] if r['kind']=='matched_copy' and len(r['stages'])==6 and r['branches'][0]==0);v=postpone(row['root'],row['trials'][1]['trace'],True);out['six_stage_erasure_postponement']=v;print(json.dumps(out,indent=2))
if __name__=='__main__':main()
