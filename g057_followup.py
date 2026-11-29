"""One further wire on the partially cleaned candidates, no additional agents."""
import itertools,json
from pathlib import Path
from g056_screen import probe

def search(parents):
 seen=set();out=dict(designs=0,valid_both=0,matching=0,clean_one=0,clean_both=0,hits=[])
 for p in parents:
  es=tuple(tuple(tuple(x) for x in e) for e in p['edges']);k=p['kinds'].copy();var=p['var'];used={x for e in es for x in e}
  free=[(i,j) for i,s in enumerate(k,1) if i!=7 for j in range(1 if s=='epsilon' else 3) if (i,j) not in used]
  for a,b in itertools.combinations(free,2):
   if a[1]==b[1]==0:continue
   edges=tuple(sorted((*es,(a,b))));key=(edges,tuple(k),var)
   if key in seen:continue
   seen.add(key);out['designs']+=1
   k[var-1]='gamma';g=probe(edges,k);k[var-1]='delta';d=probe(edges,k)
   if g is None or d is None:continue
   out['valid_both']+=1
   if g[:2]!=('gamma',True) or d[:2]!=('delta',True):continue
   out['matching']+=1
   if g[2] or d[2]:out['clean_one']+=1
   if g[2] and d[2]:out['clean_both']+=1;out['hits'].append(dict(edges=edges,kinds=k.copy(),var=var,G=g,D=d))
 return out
if __name__=='__main__':
 d=search(json.loads(Path('g057_search.json').read_text())['hits']);Path('g057_followup.json').write_text(json.dumps(d,indent=2)+'\n');print(d)
