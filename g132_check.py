"""Independent class count, phase checks, positive/negative pins and native certificates."""
from g132_expand import *
from g132_strands import classes,query
from itertools import combinations_with_replacement
from g119_period import all_ideals,maximum_ideal
from g119_period import phase_graph
from g130_verify_routes import compare

def normalize(s):
    z=shape(s);M=s['order'].count('M');n=M//2;l=dict(z['lengths']);mp=sorted(range(M),key=lambda i:-l[i]);inv={old:i for i,old in enumerate(mp)};q=deepcopy(s)
    for sp,off in [('g',M),('d',M+n)]:
        ap=sorted(range(n),key=lambda i:-l[off+i]);q[sp]=[2*inv[s[sp][j]//2]+s[sp][j]%2 for j in mp+[M+2*a+i for a in ap for i in (0,1)]]
    return q,shape(q)

def count_classes(M,U):
    # Independent enumeration of distributions into a residual bin and labelled eligible paths.
    n=M//2;allset=set();eligible=[*range(U),*range(M,2*M)]
    for i,j in combinations_with_replacement([-1]+eligible,2):
        lens=[2]*U+[0]*(M-U)+[1]*M
        for k in (i,j):
            if k!=-1:lens[k]+=2
        key=tuple(sorted(lens[:U],reverse=True)+lens[U:M]+sorted(lens[M:M+n],reverse=True)+sorted(lens[M+n:],reverse=True));allset.add(key)
    return allset

def experiment():
    stats=Counter();pins=[];summaries=[];hist=Counter();tops=set();rng=random.Random(132005)
    for M,U,count in [(6,1,12),(8,2,13)]:assert set(classes(M,U))==count_classes(M,U) and len(classes(M,U))==count;stats['class_counts']+=1
    for name,s,w,z in seeds():
        q,a=normalize(s);l=tuple(v for _,v in a['lengths']);M=q['order'].count('M');U=len(a['entries']);assert l in classes(M,U);assert query(M,U,l,'none',3000,pin=q)['status']=='sat';assert query(M,U,l,'both',3000,pin=q)['status']=='unsat';assert fast_shape(s)==[v for _,v in z['lengths']];pins.append(dict(name=name,spec=q,lengths=l,positive='sat',full_cover='unsat'));stats['pinned_controls']+=1
        for _ in range(200):
            q=deepcopy(s);sp=rng.choice(('g','d'));i,j=rng.sample(range(2*M),2);q[sp][i],q[sp][j]=q[sp][j],q[sp][i];a=shape(q);v=fast_shape(q);assert (a is None)==(v is None);assert a is None or v==[l for _,l in a['lengths']];stats['fast_shape_comparisons']+=1
    for f in ('g132_realize.json','g132_refined_native.json','g132_adaptive_native.json'):
        for r in read(f)['rows']:
            stats['native_queries']+=1;stats['native_'+str(r.get('native_status'))]+=1
            if 'witness' not in r:continue
            c=r['witness'];u=clone(c['initial']);assert connected(u) and set(u.active_pairs())<=set(map(tuple,c['trace'])) and not any(c['shedding']) and not passive(u)[0];assert audit(r['spec'])['valid'];z=shape(r['spec']);ce=r['certificate'];g=nx.DiGraph();g.add_nodes_from(range(len(c['trace'])));g.add_edges_from((x,y) for x,y,k in ce['phase_edges']);assert set(map(tuple,z['edges']))==set(g.edges);weights=[2 if k=='M' else -2 for k in r['spec']['order']];gain,ideal=maximum_ideal(g,weights);assert gain==all_ideals(g,weights)[-1][0]==z['gain']==ce['pump']['gain'];assert ce['pump']['population']==len(u.agents)+gain*ce['pump']['periods'];assert compare(c)==r['ann_checks'];k=repr(canon(u));tops.add(k);stats['witnesses']+=1;stats['phase_edge_checks']+=len(g.edges);stats['ann_lag_checks']+=r['ann_checks'];stats['recurrence_periods']+=r['replay']['periods']+ce['replay']['periods'];stats['recurrence_rewrites']+=r['replay']['rewrites']+ce['replay']['rewrites'];stats['alternative_rewrites']+=ce['pump']['rewrites'];stats['full_ancestry']+=z['covered_ann']==r['ledger']['M'];hist[r['ledger']['M'],r['ledger']['R'],z['gain'],z['covered_creation'],z['covered_ann']]+=1;summaries.append(dict(file=f,M=r['ledger']['M'],R=r['ledger']['R'],U=len(z['entries']),initial_population=len(u.agents),peak=r['replay']['peak'],gain=gain,covered_creation=z['covered_creation'],covered_ann=z['covered_ann'],pump=ce['pump'],closed=r['ledger']['closed']))
    stats['distinct_initial_topologies']=len(tops);return dict(stats=dict(stats),hist=[[*k,v] for k,v in sorted(hist.items())],pins=pins,rows=summaries)
if __name__=='__main__':
    z=experiment();write('g132_check.json',z);print(z['stats'],flush=True)
