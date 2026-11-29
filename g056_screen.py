"""Reproducible bounded local binary-topology survey for G-056.

Around each nine-agent self-timed motif, swap zero or one pair of non-source
wire endpoints; independently select one of original helpers 3,4,5,6 as the
variable gamma/delta input; vary the other three helper kinds. Source (1,2)
is fixed gamma-delta, and the dock/relay kinds stay fixed. No global search
or impossibility claim follows from a zero in this local family.
"""
from __future__ import annotations
import itertools,json
from pathlib import Path
from genesis_kernel import Universe
from g056_selftimed import EDGE_BANK, INITIAL_KINDS
ROOT=Path(__file__).resolve().parent
SYMBOL={'G':'gamma','D':'delta'}

def mutated(es):
 yield tuple(es),'original'
 for i,j in itertools.combinations(range(1,len(es)),2):
  for mode in (0,1):
   a,b=es[i];c,d=es[j];out=list(es)
   if mode==0:out[i]=(a,d);out[j]=(c,b)
   else:out[i]=(a,c);out[j]=(b,d)
   yield tuple(out),f'{i}:{j}:{mode}'

def probe(edges,kinds):
 u=Universe(capacity=130,fuel=65)
 for k in kinds:u.new_agent(k)
 try:
  for a,b in edges:u.connect(a,b)
  if u.active_pairs()!=[(1,2)]:return None
  original_next_id=u.next_id
  for _ in range(65):
   pairs=u.active_pairs()
   if not pairs:break
   u.rewrite(*pairs[0])
  else:return None
  peer=u.wires.get((7,1))
  symbol=u.agents.get(peer[0]) if peer else None
  native=bool(peer and peer[1]==0 and peer[0]>=original_next_id)
  clean=bool(native and all((peer[0],j) not in u.wires for j in (1,2)))
  return symbol,native,clean,u.tick
 except (RuntimeError,ValueError,AssertionError,RecursionError):return None

def screen():
 counts={'designs':0,'valid_both':0,'native_matching_outputs_both':0,
  'clean_one_given_native_both':0,'clean_both':0,'invalid':0}
 examples=[]
 for scaffold in 'GD':
  for edges,mutation in mutated(EDGE_BANK[scaffold]):
   for var_agent in (3,4,5,6):
    other=[x for x in (3,4,5,6) if x!=var_agent]
    for helpers in itertools.product('GD',repeat=3):
     kinds=list(INITIAL_KINDS)
     for i,b in zip(other,helpers):kinds[i-1]=SYMBOL[b]
     counts['designs']+=1
     kinds[var_agent-1]='gamma';a=probe(edges,kinds)
     kinds[var_agent-1]='delta';b=probe(edges,kinds)
     if a is None or b is None:counts['invalid']+=1;continue
     counts['valid_both']+=1
     if a[0]=='gamma' and b[0]=='delta' and a[1] and b[1]:
      counts['native_matching_outputs_both']+=1
      if a[2] or b[2]:
       counts['clean_one_given_native_both']+=1
       if len(examples)<8:examples.append({'scaffold':scaffold,'mutation':mutation,'variable_helper':var_agent,'other_helpers':''.join(helpers),'G':a,'D':b})
      if a[2] and b[2]:counts['clean_both']+=1
 assert counts['designs']==3648
 assert counts['valid_both']+counts['invalid']==counts['designs']
 return {'objective':'G-056','family':'2 motifs x (1 original + 8 choose 2 x 2 swaps) x 4 variable-helper positions x 2^3 fixed-helper types',
  'scope':'Nine original agents; fixed source gamma-delta active pair; one original helper symbol varied; first-pair schedule; <=65 native rewrites and capacity 130; not exhaustive of Genesis',
  'identical_edges_across_binary_probe':True,'no_runtime_host_graph_edits':True,
  **counts,'positive_examples':examples}

if __name__=='__main__':
 d=screen();(ROOT/'g056_screen.json').write_text(json.dumps(d,indent=2,sort_keys=True)+'\n');print(d)
