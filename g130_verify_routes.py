"""Independent native phase-edge checks of endpoint path certificates."""
from g130_endpoints import *

def compare(c):
    z=extract(c);a=audit(z['spec']);assert a['valid'];u=clone(z['initial']);m={int(x):y for x,y in z['mapping'].items()};tr=z['trace'];g=phase_graph(fixed_transducer(u,tr,m));neg={i for i,k in enumerate(z['spec']['order']) if k!='M'}
    predicted={}
    for p in a['principal_paths']:
        t,k=p['start_event']
        for j,h in p['splices']:
            d=k-h;assert d>=0;key=(j,t);predicted[key]=min(predicted.get(key,d),d)
    actual={(x,y):data['lag'] for x,y,data in g.edges(data=True) if x in neg};assert actual==predicted,(actual,predicted,z['spec'])
    return len(actual)

def experiment():
    controls=list(catalogue())+[r['witness'] for r in read('g129_synthesis.json')['pinned']];stats=Counter();rows=[];tops=set()
    for c in controls:
        if extract(c)['permanent']:continue
        stats['inherited_records']+=1;stats['inherited_ann_edge_checks']+=compare(c)
    for i,r in enumerate(read('g130_timing.json')['rows']):
        if 'witness' not in r:continue
        c=r['witness'];u=clone(c['initial']);a=r['lineage'];k=repr(canon(u));tops.add(k);p=period(c);assert p['M']==6 and p['R']==2 and p['Q']==2 and p['X']==0 and a['stats']['entries']==2;assert connected(u);assert not any(c['shedding']);n=compare(c);stats['new_ann_edge_checks']+=n;stats['new_witnesses']+=1
        g=nx.DiGraph();g.add_nodes_from(range(12));g.add_edges_from((x,y) for x,y,l in r['certificate']['phase_edges']);pos={j for j,x in enumerate(r['spec']['order']) if x=='M'};targets={x['target'] for x in a['directed_returns']};covered=set().union(*(nx.descendants(g.subgraph(pos),t)|{t} for t in targets));assert len(covered)==3 and a['gain']==6 and len(a['covered'])==5
        stats['periods']+=r['replay']['periods']+r['certificate']['replay']['periods'];stats['rewrites']+=r['replay']['rewrites']+r['certificate']['replay']['rewrites'];stats['pump_rewrites']+=r['certificate']['pump']['rewrites'];stats['stranded_ann']+=len(a['stranded']);stats['return_entries']+=len(targets)
        rows.append(dict(index=i,population=c['population'],gain=a['gain'],covered_creation=sorted(covered),covered_ann=a['covered'],stranded=a['stranded'],return_targets=sorted(targets),ann_edges=n,final_pump=r['certificate']['pump']['population'],connected=True,canon=k))
    stats['distinct_topologies']=len(tops);return dict(stats=dict(stats),rows=rows)
if __name__=='__main__':
    z=experiment();write('g130_routes.json',z);print(z['stats'],flush=True)
