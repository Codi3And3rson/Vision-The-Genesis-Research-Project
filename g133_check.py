"""Independent checks of the birth-cut identity and native witnesses."""
from g133_components import *
from g132_check import normalize
from g133_strands import query,classes

def routes(s):
    _,b,death,*_=endpoint_graph(s)
    return [(b[a],death[a],a[0]) for a in b]

def cutcheck(s,z,brute=False):
    g=nx.DiGraph();g.add_nodes_from(range(len(s['order'])));g.add_edges_from(z['edges']);rr=routes(s);wg=[1 if k=='M' else -2 if k=='G' else 0 for k in s['order']];wd=[1 if k=='M' else -2 if k=='D' else 0 for k in s['order']];w=[a+b for a,b in zip(wg,wd)]
    gain,ideal=maximum_ideal(g,w);assert gain==z['gain'];choices=[(gain,ideal)]
    if brute:choices=all_ideals(g,w)
    for value,I in choices:
        I=set(I);assert all(a in I or b not in I for a,b,sp in rr)
        for sp,ws in [('g',wg),('d',wd)]:assert sum(ws[j] for j in I)==sum(a in I and b not in I and k==sp for a,b,k in rr)
        assert value==sum(a in I and b not in I for a,b,k in rr)
    return len(choices)

def experiment():
    z=read('g133_components.json');stats=Counter();rng=random.Random(133006);sample=set(rng.sample(range(len(z['rows'])),120));native=[];pins=[]
    for i,r in enumerate(z['rows']):
        stats['cut_graphs']+=1;stats['ideal_checks']+=cutcheck(r['spec'],r['result'],i in sample)
    for f in ('g132_realize.json','g132_refined_native.json','g132_adaptive_native.json','g133_native.json'):
        for r in read(f)['rows']:
            if 'witness' not in r:continue
            s=r['spec'];a=shape(s);stats['native_cut_graphs']+=1;stats['native_ideal_checks']+=cutcheck(s,a,True)
            if f=='g133_native.json':
                c=r['witness'];u=clone(c['initial']);assert connected(u) and not any(c['shedding']) and set(u.active_pairs())<=set(map(tuple,c['trace']));assert audit(s)['valid'];assert set(map(tuple,a['edges']))=={(x,y) for x,y,l in r['certificate']['phase_edges']};assert compare(c)==r['ann_checks'];assert r['certificate']['pump']['population']==len(u.agents)+a['gain']*r['certificate']['pump']['periods'];stats['new_native']+=1;stats['native_rewrites']+=r['replay']['rewrites']+r['certificate']['replay']['rewrites'];stats['pump_rewrites']+=r['certificate']['pump']['rewrites'];native.append(dict(initial=len(u.agents),gain=a['gain'],creation=a['covered_creation'],ann=a['covered_ann'],R=r['ledger']['R'],peak=r['replay']['peak'],pump=r['certificate']['pump']))
                q,z0=normalize(grouped(c));l=tuple(v for _,v in z0['lengths']);same=q['g'][0]//2==q['d'][0]//2;p='same' if same else 'different';assert query(8,2,l,'none',3000,pin=q,partition=p)['status']=='sat';assert query(8,2,l,'none',3000,pin=q,partition=p,strong=True)['status']=='unsat';assert query(8,2,l,'none',3000,pin=q,partition='different' if same else 'same')['status']=='unsat';pins.append(dict(spec=q,lengths=l,partition=p,edge_exact='sat',strong='unsat',opposite_partition='unsat'));stats['pins']+=3
    return dict(stats=dict(stats),native=native,pins=pins)
if __name__=='__main__':
    z=experiment();write('g133_check.json',z);print(z['stats'],z['native'],flush=True)
