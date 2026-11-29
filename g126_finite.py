"""Independent finite occurrence-level test of the lifetime handshake theorem."""
from g126_handshake import *

def occurrence(initial,trace):
    u=clone(initial);born={};parent={};route={};stats=Counter();records=[]
    # Exact directed-wire provenance tracked independently by transition; keep prior annihilation output flags.
    flags={w:frozenset() for w in edges(u) if oriented(u,w)}
    for t,p in enumerate(trace):
        p=tuple(p);k=u.agents[p[0]]!=u.agents[p[1]];a,b=p;pr=tuple(sorted(((a,0),(b,0))));newid=u.next_id
        if k:
            stats['mixed']+=1;g,d=(a,b) if u.agents[a]=='gamma' else (b,a)
            if g in parent and d in parent:
                dp,ga=parent[g];gp,da=parent[d]
                if dp in born and gp in born:
                    stats['eligible']+=1;bg,sg=born[gp];bd,sd=born[dp];same=bg==bd;ports_match=ga==sg and da==sd;handshake=same and ports_match;actual=bool(flags[pr]);assert handshake != actual,(initial,trace,t,handshake,actual)
                    stats['return']+=actual;stats['clean_handshake']+=handshake;stats['birth_mismatch']+=not same;stats['port_mismatch']+=not ports_match
                    if actual:records.append(dict(event=t,pair=p,grandparents=[bg,bd],slots=[sg,sd],aux_indices=[ga,da],directed_ann_events=sorted(flags[pr])))
            for j in range(4):
                a0=newid+j;born[a0]=(t,j%2+1);parent[a0]=(g if j<2 else d,j%2+1)
        v,z=transition(u,p);new={}
        for w in edges(v):
            if not oriented(v,w):continue
            prev=[x for x in flags if z['routes'][x]==w]
            if w in z['births']:assert not prev;new[w]=frozenset()
            else:
                assert len(prev)==1;new[w]=flags[prev[0]]|({t} if not k and w in z['outputs'] else set())
        flags=new;u=v
    return stats,records

def experiment():
    stats=Counter();examples=[];rows=[]
    for group,rs in [('g118',read('g118_survey.json')['rows']),('g120',read('g120_native.json')['rows'])]:
        for i,r in enumerate(rs):
            s,z=occurrence(r['initial'],r['path']['trace']);stats.update(s);stats['records']+=1;stats['roots_with_eligible']+=bool(s['eligible']);stats['roots_with_return']+=bool(s['return']);rows.append(dict(group=group,index=i,stats=dict(s)))
            if z and len(examples)<6:examples.append(dict(group=group,index=i,initial=r['initial'],trace=r['path']['trace'],returns=z))
    return dict(stats=dict(stats),examples=examples,rows=rows)
if __name__=='__main__':
    r=experiment();write('g126_finite.json',r);print(r['stats'],flush=True)
