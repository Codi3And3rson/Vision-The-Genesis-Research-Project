"""G-057: free-port completion of G-056 matching candidates."""
import itertools,json
from pathlib import Path
from g056_screen import mutated,probe
from g056_selftimed import EDGE_BANK,INITIAL_KINDS

def candidates():
 for motif in 'GD':
  for edges,mut in mutated(EDGE_BANK[motif]):
   for var in (3,4,5,6):
    for vals in itertools.product(('gamma','delta'),repeat=3):
     k=list(INITIAL_KINDS)
     for i,v in zip([i for i in (3,4,5,6) if i!=var],vals):k[i-1]=v
     k[var-1]='gamma';a=probe(edges,k)
     k[var-1]='delta';b=probe(edges,k)
     if a and b and a[:2]==('gamma',True) and b[:2]==('delta',True):yield motif,mut,var,k,edges

def search():
 stats=dict(designs=0,valid_both=0,matching=0,clean_one=0,clean_both=0); hits=[]; seen=set(); parents=0
 for motif,mut,var,k,edges in candidates():
  parents+=1
  used={p for e in edges for p in e};free=[(i,j) for i in range(1,10) for j in range(3) if (i,j) not in used and i!=7]
  for extra in (None,'gamma','delta','epsilon'):
   kinds=k+([extra] if extra else [])
   ports=free+([(10,j) for j in range(1 if extra=='epsilon' else 3)] if extra else [])
   pairs=[(a,b) for a,b in itertools.combinations(ports,2) if not(a[1]==b[1]==0)]
   for n in (1,):
    for additions in itertools.combinations(pairs,n):
     if len({p for e in additions for p in e})!=2*n:continue
     if extra and not any(p[0]==10 for e in additions for p in e):continue
     es=tuple(sorted(tuple(sorted(e)) for e in (*edges,*additions)))
     key=(es,var,tuple(kinds));
     if key in seen:continue
     seen.add(key);stats['designs']+=1
     kinds[var-1]='gamma';a=probe(es,kinds)
     kinds[var-1]='delta';b=probe(es,kinds)
     if a is None or b is None:continue
     stats['valid_both']+=1
     if a[:2]!=('gamma',True) or b[:2]!=('delta',True):continue
     stats['matching']+=1
     if a[2] or b[2]:
      stats['clean_one']+=1;hits.append(dict(edges=es,kinds=kinds.copy(),var=var,G=a,D=b,parent=[motif,mut]))
     if a[2] and b[2]:
      stats['clean_both']+=1
 return dict(objective='G-057',parents=parents,**stats,hits=hits)
if __name__=='__main__':
 d=search();Path('g057_search.json').write_text(json.dumps(d,indent=2)+'\n');print({k:v for k,v in d.items() if k!='hits'});print(d['hits'][:2])
