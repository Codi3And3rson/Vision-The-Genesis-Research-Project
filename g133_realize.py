"""Native realization of novel graph classes from the expanded endpoint search."""
from g132_expand import *

def graph(s,z):
    g=nx.DiGraph();g.add_nodes_from((i,dict(color=k+str(i in z['entries']))) for i,k in enumerate(s['order']));g.add_edges_from(z['edges']);return g

def experiment():
    known=defaultdict(list);groups=[];rows=[];rng=random.Random(133005)
    def add(s,z):
        g=graph(s,z);key=nx.weisfeiler_lehman_graph_hash(g,node_attr='color')
        if any(nx.is_isomorphic(g,h,node_match=lambda a,b:a==b) for h in known[key]):return False
        known[key].append(g);return True
    for f in ('g132_realize.json','g132_refined_native.json','g132_adaptive_native.json'):
        for r in read(f)['rows']:
            if 'witness' in r:add(r['spec'],shape(r['spec']))
    candidates=[]
    for line in open('g133_search_rows.txt'):
        gain,C,A,*q=map(int,line.split())
        if gain==6 or A==8:
            candidates.append((gain,C,A,q))
    rng.shuffle(candidates);candidates.sort(key=lambda v:(v[0],-v[2]));count=Counter();jobs=[]
    for gain,C,A,q in candidates:
        if count[gain>=8]>=4:continue
        s=dict(order=['M']*8+['G']*4+['D']*4,g=q[:16],d=q[16:],delays=[],scaffold=[]);z=shape(s);assert z and (z['gain'],z['covered_creation'],z['covered_ann'])==(gain,C,A)
        if not add(s,z):continue
        count[gain>=8]+=1;row=dict(seed='g133_novel_'+str(len(groups)),spec=s,result=z);groups.append(row);order=s['order'].copy();rng.shuffle(order);jobs.append((row,order,not z['cycles']))
        if len(groups)==8:break
    print('selected',len(groups),[(r['result']['gain'],r['result']['covered_ann'],r['result']['covered_creation']) for r in groups],flush=True)
    with ProcessPoolExecutor(max_workers=4) as p:
        for r in p.map(realize,jobs):
            rows.append(r);print(r['source'],r['timing_status'],r.get('native_status'),r.get('connected'),flush=True);write('g133_native.json',dict(groups=groups,rows=rows))
    return dict(groups=groups,rows=rows)
if __name__=='__main__':
    z=experiment();write('g133_native.json',z)
