"""Lifetime-only mixed propagation from a unique potential return target."""
from g126_handshake import *

def propagation(spec):
    h=handshake(spec);assert len(h['requires_return'])<=1;pos={r['phase'] for r in h['rows']};g=nx.DiGraph();g.add_nodes_from(pos);mp=[i for i,k in enumerate(spec['order']) if k=='M']
    for r in h['rows']:
        if not r['clean']:continue
        j=r['phase'];b0=r['grandparents'][0][0];parents={mp[s[1]//2] for s in r['consumed']}|{b0};g.add_edges_from((i,j) for i in parents)
    if not h['requires_return']:return dict(target=None,known_edges=sorted(g.edges()),reachable=[],gain_lower_bound=2*len(pos))
    t=h['requires_return'][0];reach=nx.descendants(g,t)|{t}
    return dict(target=t,known_edges=sorted(g.edges()),reachable=sorted(reach),gain_lower_bound=2*(len(pos)-len(reach)))

def experiment():
    s=targeted_specs();stats=Counter();hist=Counter();rows=[]
    for r in s['rows']:
        z=propagation(r['spec']);stats['eligible']+=1;stats['all_mixed_reachable']+=z['gain_lower_bound']==0;hist[len(z['reachable'])]+=1;rows.append(dict(source=r['source'],spec=r['spec'],**z))
    # All periodic controls have U=0. Verify the complete mixed-to-mixed subgraph.
    groups=[read('g122_lineage.json')['rows'],[r['unrestricted_witness'] for r in read('g122_near.json')['rows'] if r.get('unrestricted')=='sat'],[r['plain']['witness'] for r in read('g123_search.json')['rows'] if 'plain' in r],[r['models'][0]['witness'] for r in read('g125_models.json')['rows']],[r['control'] for r in read('g126_combine.json')['rows'] if r['control']]]
    for group in groups:
        for c in group:
            z=extract(c);a=analyse(z['initial'],z['trace'],z['mapping']);q=propagation(z['spec']);p={i for i,k in enumerate(z['spec']['order']) if k=='M'};actual={(i,j) for i,j in a['phase_edges'] if i in p and j in p};assert actual==set(q['known_edges']),(actual,q,z['spec']);stats['native_controls']+=1;stats['native_edges']+=len(actual)
    return dict(stats=dict(stats),hist=dict(sorted(hist.items())),rows=rows)
if __name__=='__main__':
    r=experiment();write('g126_propagation.json',r);print(r['stats'],r['hist'],flush=True)
