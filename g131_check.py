from g131_shapes import *
from g130_verify_routes import compare
from g131_path_solver import query as q1
from g131_direct import query as q2
from g130_timing import reorder

def relabel(spec,mperm,gperm,dperm):
    # new phase index -> old phase index, map all birth-slot labels accordingly.
    inv={v:i for i,v in enumerate(mperm)};q=deepcopy(spec)
    for s,ap in [('g',gperm),('d',dperm)]:
        vals=[spec[s][i] for i in mperm]+[spec[s][6+2*j+k] for j in ap for k in (0,1)];q[s]=[2*inv[v//2]+v%2 for v in vals]
    return q

def normalize(r):
    s=r['spec'];z=r['result'];lens=dict(z['lengths']);m=sorted(z['entries'],key=lambda j:-lens[j]);m+=sorted(set(range(6))-set(m));g=sorted(range(3),key=lambda j:-lens[6+j]);d=sorted(range(3),key=lambda j:-lens[9+j]);q=relabel(s,m,g,d);mode='long_mix' if lens[m[0]]==4 else 'long_g' if lens[6+g[0]]==3 else 'long_d' if lens[9+d[0]]==3 else 'base';return mode,q

def experiment():
    stats=Counter();rows=[];pins={};rng=random.Random(131003)
    for r in read('g131_shapes.json')['rows']:
        mode,q=normalize(r);z=shape(q);a=r['result'];assert (z['gain'],z['covered_creation'],z['covered_ann'])==(a['gain'],a['covered_creation'],a['covered_ann']);stats['relabel_checks']+=1;pins.setdefault(mode,q)
    pins.setdefault("long_g",read("g131_lex_long_g_none.json")["spec"])
    for mode,q in pins.items():
        for name,solver in [('nested',q1),('explicit',q2)]:
            z=solver(mode,'none',timeout=4000,pin=q);assert z['status']=='sat';stats['pinned_'+name]+=1
    tops=set();old={repr(canon(clone(r['witness']['initial']))) for r in read('g130_timing.json')['rows'] if 'witness' in r}
    for f in ('g131_realize.json','g131_closed.json'):
        for r in read(f)['rows']:
            if 'witness' not in r:continue
            c=r['witness'];z=shape(r['spec']);actual={(a,b) for a,b,k in r['certificate']['phase_edges']};assert set(map(tuple,z['edges']))==actual;stats['ann_edge_checks']+=compare(c);stats['all_edge_checks']+=len(actual);stats['witnesses']+=1;stats['full_ancestry']+=z['covered_ann']==6;stats['periods']+=r['replay']['periods']+r['certificate']['replay']['periods'];stats['rewrites']+=r['replay']['rewrites']+r['certificate']['replay']['rewrites'];stats['growth_rewrites']+=r['certificate']['pump']['rewrites'];k=repr(canon(clone(c['initial'])));tops.add(k);rows.append(dict(file=f,group=r['group'],population=c['population'],gain=z['gain'],covered_creation=z['covered_creation'],covered_ann=z['covered_ann'],initial_canon=k,pump=r['certificate']['pump']))
    stats['distinct_topologies']=len(tops);stats['new_vs_G130']=len(tops-old);return dict(stats=dict(stats),rows=rows,pins=pins)
if __name__=='__main__':
    z=experiment();write('g131_check.json',z);print(z['stats'],flush=True)
