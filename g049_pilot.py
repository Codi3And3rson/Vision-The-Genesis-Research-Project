from genesis_kernel import Universe, digest
from g016_port import token
from g036_selector import relabel
import random

def initial(bit='G'):
 u=Universe(capacity=80,fuel=100)
 for s in ('gamma','gamma' if bit=='G' else 'delta','gamma','delta','delta','gamma'):
  u.new_agent(s)
 for p,q in [((1,0),(2,0)),((3,1),(4,1)),((1,2),(6,0)),((2,1),(5,0)),((3,0),(2,2)),((6,2),(1,1))]:
  u.connect(p,q)
 u.validate();return u,{'source_gamma':1,'source_bit':2,'receiver':3,'register':4,'helper_delta':5,'helper_gamma':6}

def test(bit,scheduler='min',seed=0,relabel_seed=None):
 u,roles=initial(bit)
 if relabel_seed is not None:u,roles=relabel(u,roles,relabel_seed)
 orig=set(u.agents);rng=random.Random(seed);ev=[];hits=[]
 for step in range(50):
  ps=u.active_pairs()
  if not ps:break
  pair=ps[0] if scheduler=='min' else ps[-1] if scheduler=='max' else rng.choice(ps)
  if roles['receiver'] in pair:
   other=next(x for x in pair if x!=roles['receiver'])
   hits.append({'step':step,'carrier_symbol':u.agents[other],'native_born':other not in orig})
  rule=u.rewrite(*pair)
  ev.append(rule)
 else:raise RuntimeError('timeout')
 return hits,token(u,(roles['register'],1)),ev,u.state()

if __name__=='__main__':
 for bit in 'GD':
  a=test(bit)
  print(bit,a[:3]);c={}
  for i in range(60):
   for sch in ('min','max','random'):
    b=test(bit,sch,i,i)
    key=(repr(b[0]),repr(b[1]),len(b[2]))
    c[key]=c.get(key,0)+1
  print('outcomes',c)
