from g049_pilot import initial
from genesis_kernel import Universe
from g016_port import token
import itertools, random


def test(edges,bit,schedule='min',seed=0):
 u,roles=initial(bit)
 u.new_agent('gamma');u.new_agent('delta')
 for a,b in edges:u.connect(a,b)
 assert u.active_pairs()==[(1,2)]
 r=random.Random(seed);birth_threshold=u.next_id;hits=[];counts=[]
 for step in range(30):
  ap=u.active_pairs()
  if not ap:break
  pair=ap[0] if schedule=='min' else ap[-1] if schedule=='max' else r.choice(ap)
  if 7 in pair:
   other=pair[0] if pair[1]==7 else pair[1]
   hits.append((step,u.agents[other],other>=birth_threshold))
  counts.append(u.rewrite(*pair))
 else:return None
 return hits,token(u,(8,1)),len(counts),counts,u

if __name__=='__main__':
 base,roles=initial('G')
 free=[(i,j) for i,s in base.agents.items() for j in range(3) if (i,j) not in base.wires]
 print('FREE',free)
 for c in free:
  if c[1]==0:continue
  extra=[((7,1),(8,1)),((7,0),c)]
  a=test(extra,'G');b=test(extra,'D')
  if a and b:
   print('contact',c,'G',a[:3],'D',b[:3])
