"""Unreleased exploratory search: fixed wiring, first symbol changed only. Never count this as a production demonstration."""
from genesis_kernel import Universe
import random, itertools, sys, json, time
from collections import Counter

def build(symbols,edges):
 u=Universe(capacity=128,fuel=45)
 for s in symbols:u.new_agent(s)
 for e in edges:u.connect(*e)
 u.validate()
 return u

def drain(symbols, edges, limit=25):
 try:u=build(symbols,edges)
 except (AssertionError,ValueError,RuntimeError):return None
 born=len(symbols)+1
 hits=[];events=[]
 for i in range(limit):
  ps=u.active_pairs()
  if not ps:break
  if i>0 and len(ps)>6:return None
  p=ps[0]
  if 3 in p:
   other=p[0] if p[1]==3 else p[1]
   hits.append((i,u.agents[other],other>=born))
  try:r=u.rewrite(*p)
  except (AssertionError,ValueError,RuntimeError):return None
  events.append(r)
 else:return None
 return hits,events,u

# Variable input is node 2. Constant first trigger (1,0)-(2,0).
# Dedicated downstream receiver is node 3; node 4 anchors its readout on port 1.
def rand_seed(rng, n=9):
 symbols=['gamma','gamma','gamma','delta']+[rng.choice(('gamma','delta')) for _ in range(n-4)]
 ports=[(i,j) for i,s in enumerate(symbols,1) for j in range(0 if s=='epsilon' else 3)]
 taken=set();edges=[]
 def link(x,y):
  if x==y or x in taken or y in taken: return False
  taken.add(x);taken.add(y);edges.append((x,y));return True
 link((1,0),(2,0));link((3,1),(4,1))
 # Source at least one signal branch; select helper principals to connect to the 4 source auxiliary ports
 helps=list(range(5,n+1))
 rng.shuffle(helps)
 for p in rng.sample([(1,1),(1,2),(2,1),(2,2)],rng.randrange(2,5)):
  eligible=[h for h in helps if (h,0) not in taken]
  if eligible:link(p,(rng.choice(eligible),0))
 # receiver principal to a selected helper auxiliary, source auxiliary, or register aux
 candidates=[p for p in ports if p[1]!=0 and p not in taken and p[0]!=3]
 if candidates:link((3,0),rng.choice(candidates))
 rng.shuffle(ports)
 free=[p for p in ports if p not in taken]
 for i,p in enumerate(free):
  if p in taken or rng.random()<0.25:continue
  opts=[q for q in free[i+1:] if q not in taken and q!=p]
  if opts:link(p,rng.choice(opts))
 return symbols,edges

if __name__=='__main__':
 rng=random.Random(49049); best=Counter();t=time.monotonic()
 for attempt in range(int(sys.argv[1]) if len(sys.argv)>1 else 10000):
  s,e=rand_seed(rng)
  if len(e)<5:continue
  a=drain(s,e)
  if not a:continue
  s2=s[:];s2[1]='delta'
  b=drain(s2,e)
  if not b:continue
  best['valid_pair']+=1
  ha=[h for h in a[0] if h[0]>=1 and h[2]]
  hb=[h for h in b[0] if h[0]>=1 and h[2]]
  if ha and hb:
   best['both_deliver_born']+=1
   if {x[1] for x in ha}!={x[1] for x in hb}:
    print('DISCOVERED',attempt,json.dumps({'symbols':s,'edges':e,'gamma_hits':a[0],'delta_hits':b[0],'gamma_rules':a[1],'delta_rules':b[1]}),flush=True)
    break
  if attempt%5000==0:print('progress',attempt,best,'seconds',round(time.monotonic()-t,1),flush=True)
 print('summary',best,flush=True)
