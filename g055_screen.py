"""Restricted two-pair relay insertion survey; no completeness claim."""
from __future__ import annotations
import itertools,json
from pathlib import Path
from genesis_kernel import Universe
from g054_screen import SCAFFOLDS
ROOT=Path(__file__).resolve().parent
K={'G':'gamma','D':'delta'}
def probe(edges,kinds,bit):
 u=Universe(capacity=125,fuel=75)
 for kind in kinds:u.new_agent(K[bit] if kind is None else kind)
 for a,b in edges:u.connect(a,b)
 born=set()
 for _ in range(75):
  ps=u.active_pairs()
  if not ps:break
  n=u.next_id;u.rewrite(*ps[0]);born.update(range(n,u.next_id))
 else:return None
 peer=u.wires.get((3,1))
 symbol=u.agents.get(peer[0]) if peer else None
 principal_born=bool(peer and peer[1]==0 and peer[0] in born)
 clean=bool(principal_born and all((peer[0],p) not in u.wires for p in (1,2)))
 return symbol,principal_born,clean

def screen():
 counts={'designs':0,'resource_safe_two_worlds':0,'both_correct_native_born':0,
         'gamma_clean_given_correct':0,'delta_clean_given_correct':0,
         'both_clean':0,'exceptions':0}
 examples=[]
 for scaffold,base in SCAFFOLDS.items():
  for replaced_index in range(1,7):
   old=base[replaced_index]
   for relay in ('gamma','delta'):
    for j,k in itertools.product((1,2),repeat=2):
     new_edges=tuple(edge for index,edge in enumerate(base) if index!=replaced_index)+(
       ((8,0),(9,0)),(old[0],(8,j)),(old[1],(9,k)))
     for helper_bits in itertools.product(('G','D'),repeat=4):
      kinds=('gamma',None,'gamma',*(K[b] for b in helper_bits),relay,relay)
      counts['designs']+=1
      try:a=probe(new_edges,kinds,'G');b=probe(new_edges,kinds,'D')
      except (RuntimeError,AssertionError,ValueError,RecursionError):
       counts['exceptions']+=1;continue
      counts['resource_safe_two_worlds']+=1
      if not (a and b and a[0]=='gamma' and b[0]=='delta' and a[1] and b[1]):continue
      counts['both_correct_native_born']+=1
      counts['gamma_clean_given_correct']+=int(a[2])
      counts['delta_clean_given_correct']+=int(b[2])
      if a[2] and b[2]:
       counts['both_clean']+=1
       if len(examples)<10:examples.append({'scaffold':scaffold,'replaced_index':replaced_index,
        'relay':relay,'port_choices':[j,k],'helpers':''.join(helper_bits)})
 assert counts['designs']==1536
 return {'objective':'G-055','family':'2 scaffolds x 6 non-source wires x 2 same-kind relay types x 4 port placements x 16 helper assignments',
  'only_the_initial_input_symbol_changes':True,'original_kernel_unchanged':True,
  'scope':'Nine agents, initial relay plus source active pair, 75-rewrite and 125-agent limits, min scheduler',
  **counts,'examples':examples}
if __name__=='__main__':
 d=screen();(ROOT/'g055_screen.json').write_text(json.dumps(d,indent=2,sort_keys=True)+'\n');print(d)
