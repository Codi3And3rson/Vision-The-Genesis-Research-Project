"""Observer-only birth quartet motifs and matched prospective delta-consumption motifs."""
import json,itertools
from collections import Counter,defaultdict
from fractions import Fraction
from g135_identity import prepared,clone
from g140_fingerprint import template,rotations
from g139_search import ends

def birthmotifs(w):
    kinds=template(w)[2];ev,_=prepared({'witness':w,'initial_population':len(w['initial']['agents'])},16)
    dead={a:e for e,p in ev.items() for a in p};c=Counter();n=0
    for j,s in enumerate(kinds):
        if s!='mixed':continue
        for k in (2,3):
            ds=[dead['birth',k,j,i] for i in range(4)]
            key=''.join(kinds[d[1]][0] for d in ds)+'/'+''.join(str(ds.index(d)) for d in ds)
            if k==2:c[key]+=1;n+=1
            else:
                ds0=[dead['birth',k-1,j,i] for i in range(4)];assert ds==[(a+1,b) for a,b in ds0]
    return {k:str(Fraction(v,n)) for k,v in sorted(c.items())}

def match_of(order,pairs):
    return tuple(sorted(tuple(sorted(order.index(x) for x in p)) for p in pairs))

def placements(core):
    w=core['core'];states,tr,kinds,*_=template(w)
    for j,v in enumerate(states):
        eligible=[p for k,p in enumerate(tr) if k>=j and kinds[k]=='delta' and set(p)<=set(v.agents) and ends(v,p) and p not in v.active_pairs()]
        for p,q in itertools.combinations(eligible,2):
            aa=p+q;ep=ends(v,p)+ends(v,q)
            if len(set(aa))!=4 or len(set(ep))!=8 or any(x[0] in aa for x in ep):continue
            # Complete port-indexed radius-one star, including equality of neighboring agents.
            for order in itertools.permutations(aa):
                neighbors={};sig=[]
                for a in order:
                    for i in range(3):
                        b=v.wires.get((a,i))
                        if b is None:sig.append(('free',));continue
                        x,l=b
                        if x in aa:sig.append(('internal',order.index(x),l));continue
                        if x not in neighbors:neighbors[x]=len(neighbors)
                        sig.append((v.agents[x],l,neighbors[x]))
                yield tuple(sig),match_of(order,(p,q)),(j,order,tuple(sorted((tr.index(p),tr.index(q)))))

def run():
    cores=json.load(open('g136_cores.json'))['rows'];out=[];groups=defaultdict(lambda:defaultdict(dict));total=0
    rr=json.load(open('g140_reorder.json'))['rows']
    for core in cores:
        w=core['core'];b=birthmotifs(w);rots=0;re=0
        for j,z,ks in rotations(w):assert birthmotifs(z)==b;rots+=1
        for r in rr:
            if r['parent']==core['id']:assert birthmotifs(r['witness'])==b;re+=1
        n=0
        for sig,m,c in placements(core):
            groups[sig][core['id']].setdefault(m,[]).append(c);n+=1
        total+=n;out.append(dict(parent=core['id'],motifs=b,rotations=rots,reordered=re,placement_incidences=n));print(core['id'],n,b,flush=True)
    matched=[]
    for sig,by in groups.items():
        for a,b in itertools.combinations(by,2):
            if len(by[a])==len(by[b])==1 and set(by[a])!=set(by[b]):
                ma,mb=next(iter(by[a])),next(iter(by[b]));matched.append(dict(signature=sig,parents=[a,b],matchings=[ma,mb],placements=[by[a][ma],by[b][mb]],counts=[len(by[a][ma]),len(by[b][mb])]))
    matched.sort(key=lambda r:-min(r['counts']));print('matched',len(matched),'groups',len(groups),'total',total,flush=True)
    return dict(birth=out,placement_incidences=total,local_signatures=len(groups),matched=matched)
if __name__=='__main__':json.dump(run(),open('g141_motifs.json','w'),indent=2)
