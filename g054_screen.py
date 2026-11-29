"""Exhaustive finite seven-agent topology screen around two specified scaffolds.

No claim of completeness over all possible interaction nets, numbers of agents,
initial active pairs, receiver protocols, or circuit architectures.
"""
from __future__ import annotations
import itertools,json
from pathlib import Path
from genesis_kernel import Universe
ROOT=Path(__file__).resolve().parent
SCAFFOLDS={
 'A':(((1,0),(2,0)),((3,1),(1,1)),((2,2),(4,1)),((1,2),(5,0)),((2,1),(4,0)),((5,1),(6,0)),((5,2),(7,0))),
 'B':(((1,0),(2,0)),((3,1),(1,1)),((2,2),(5,1)),((1,2),(5,0)),((2,1),(4,0)),((4,1),(6,0)),((4,2),(7,0))),
}
KINDS={'G':'gamma','D':'delta'}

def partial_matchings(ports):
 ports=tuple(ports)
 if not ports:
  yield ()
  return
 first,others=ports[0],ports[1:]
 for remainder in partial_matchings(others):yield remainder
 for j,partner in enumerate(others):
  for remainder in partial_matchings(others[:j]+others[j+1:]):
   yield (((first,partner)),)+remainder


def observation(u,original):
 peer=u.wires.get((3,1))
 if not peer:return {'symbol':None,'principal':False,'born':False,'clean':False,'aux':None}
 sym=u.agents.get(peer[0]);aux=[u.wires.get((peer[0],i)) for i in (1,2)] if sym in ('gamma','delta') else None
 return {'symbol':sym,'principal':peer[1]==0,'born':peer[0] not in original,
         'clean':bool(sym in ('gamma','delta') and peer[1]==0 and peer[0] not in original and aux==[None,None]),
         'aux':[(list(x) if x else None) for x in aux] if aux else None}


def probe(variant,helper_bits,additional_edges,input_bit):
 kinds=('gamma',KINDS[input_bit],'gamma',*(KINDS[x] for x in helper_bits))
 u=Universe(capacity=110,fuel=65)
 for k in kinds:u.new_agent(k)
 for a,b in SCAFFOLDS[variant]+additional_edges:u.connect(a,b)
 original=set(u.agents)
 if u.active_pairs()!=[(1,2)]:return None
 for i in range(65):
  p=u.active_pairs()
  if not p:break
  u.rewrite(*p[0])
 else:return None
 return observation(u,original)


def screen():
 counts={'designs':0,'resource_safe_probes':0,'valid_two_worlds':0,
         'both_outputs_correct_native_principal':0,
         'one_or_more_clean_given_both_correct':0,
         'both_outputs_clean':0,'gamma_clean':0,'delta_clean':0,
         'resource_or_invalid':0}
 examples=[]
 for variant,edges in SCAFFOLDS.items():
  occupied={p for a,b in edges for p in (a,b)}
  free=tuple((j,k) for j in range(1,8) for k in range(3) if (j,k) not in occupied)
  assert len(free)==7,free
  matchings=list(partial_matchings(free))
  assert len(matchings)==232,len(matchings)
  for helper_bits in itertools.product(('G','D'),repeat=4):
   for added in matchings:
    counts['designs']+=1
    try:
     a=probe(variant,helper_bits,added,'G')
     b=probe(variant,helper_bits,added,'D')
    except (AssertionError,ValueError,RuntimeError,RecursionError):
     counts['resource_or_invalid']+=1
     continue
    counts['resource_safe_probes']+=2
    if a is None or b is None:continue
    counts['valid_two_worlds']+=1
    good=(a['symbol']=='gamma' and b['symbol']=='delta' and
          a['principal'] and b['principal'] and a['born'] and b['born'])
    if not good:continue
    counts['both_outputs_correct_native_principal']+=1
    if a['clean']:counts['gamma_clean']+=1
    if b['clean']:counts['delta_clean']+=1
    if a['clean'] or b['clean']:counts['one_or_more_clean_given_both_correct']+=1
    if a['clean'] and b['clean']:counts['both_outputs_clean']+=1
    if len(examples)<18:examples.append({'variant':variant,'helpers':''.join(helper_bits),
      'added_edges':[[list(x),list(y)] for x,y in added],
      'output_G':a,'output_D':b})
 assert counts['designs']==7424
 return {'objective':'G-054','family':'seven agents, two fixed seven-edge scaffolds, helper kinds binary, partial matchings of seven initially free ports',
         'scope':'Exactly one initial active pair; 65-rewrite and 110-agent caps; not all possible nets',
         **counts,'examples':examples}

if __name__=='__main__':
 d=screen();(ROOT/'g054_screen.json').write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
 print(json.dumps({k:v for k,v in d.items() if isinstance(v,int)},indent=2))
