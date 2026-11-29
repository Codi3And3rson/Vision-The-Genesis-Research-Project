from g051_search import build
from g050_nand import BITS
from genesis_kernel import Universe
from g036_selector import relabel
from g016_port import token
import random
SPEC=('delta','gamma','delta',1,1)
EXPECT={a+b+c:('D' if a+b!='GG' and c=='G' else 'G') for a in 'GD' for b in 'GD' for c in 'GD'}

def run(b,sch='min',seed=0,rel=None):
 u=build(b[:2],b[2],SPEC);reg=u.new_agent('delta');u.connect((reg,1),(11,1)); roles={'root':1,'a':2,'b':6,'c':9,'first_receiver':3,'second_hub':11,'register':12}
 if rel is not None:u,roles=relabel(u,roles,rel)
 initial=token(u,(roles['register'],1));original=set(u.agents)
 rng=random.Random(seed);hits=[]; events=[]
 while u.active_pairs() and u.tick<160:
  act=u.active_pairs();pair=act[0] if sch=='min' else act[-1] if sch=='max' else rng.choice(act)
  if roles['first_receiver'] in pair or roles['c'] in pair or roles['second_hub'] in pair:
   other=next(n for n in pair if n not in (roles['first_receiver'],roles['c'],roles['second_hub']))
   hits.append((u.tick, 'receiver' if roles['first_receiver'] in pair else 'C' if roles['c'] in pair else 'hub',u.agents[other],other not in original))
  events.append((pair,u.agents[pair[0]],u.agents[pair[1]],u.next_id))
  u.rewrite(*pair)
 terminal=token(u,(roles['register'],1));p=u.wires.get((roles['register'],1))
 bit='G' if terminal.get('symbol')=='gamma' else 'D' if terminal.get('symbol')=='delta' else '?'
 return dict(bit=bit,terminal=terminal,born=(p is not None and p[0] not in original),
  steps=u.tick,active=len(u.active_pairs()),initial=initial,hits=hits,roles=roles,events=events)

if __name__=='__main__':
 for b in EXPECT:
  r=run(b)
  print(b,'want',EXPECT[b],'actual',r['bit'],'initial',r['initial'],'terminal',r['terminal'],'born',r['born'],'events',r['hits'],'steps',r['steps'])
  assert r['bit']==EXPECT[b] and r['active']==0
 bad=[]
 for b in EXPECT:
  for rel in range(32):
   for mode in ('min','max','random'):
    r=run(b,mode,seed=rel+171,rel=rel)
    if r['bit']!=EXPECT[b] or r['active']!=0 or r['initial']!={'status':'linked','symbol':'delta','peer_port':1}:bad.append((b,rel,mode,r))
 print('BAD',len(bad));print(bad[:2])
