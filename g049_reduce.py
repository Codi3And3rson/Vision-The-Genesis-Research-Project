from g049_explore import build,drain
from g016_port import token
import itertools,time
S=['gamma','gamma','gamma','delta','delta','gamma','gamma','delta','gamma']
E=[((1,0),(2,0)),((3,1),(4,1)),((1,2),(9,0)),((2,1),(8,0)),((3,0),(2,2)),((8,2),(8,1)),((5,1),(6,2)),((9,2),(1,1)),((5,2),(4,2)),((4,0),(3,2)),((6,1),(9,1)),((6,0),(7,2)),((7,1),(5,0))]

def evaluate(E):
 rec=[]
 for bit in ('gamma','delta'):
  symbols=S[:];symbols[1]=bit
  u=build(symbols,E)
  if u.active_pairs()!=[(1,2)]:return None
  r=drain(symbols,E)
  if not r:return None
  hits,ev,net=r
  if len(hits)!=1 or not hits[0][2] or hits[0][0]==0:return None
  if 4 not in net.agents:return None
  t=token(net,(4,1))
  if t['status']!='linked':return None
  rec.append((hits[0][1],t,len(ev)))
 if rec[0][0]==rec[1][0] or rec[0][1]==rec[1][1]:return None
 return rec

if __name__=='__main__':
 st=time.monotonic();found=[];checks=0
 for k in range(2,len(E)+1):
  for ix in itertools.combinations(range(2,len(E)),k-2):
   es=E[:2]+[E[j] for j in ix]
   checks+=1
   res=evaluate(es)
   if res:
    print('FOUND',len(es),'at',checks,'seconds',time.monotonic()-st,'results',res,'edges',es,flush=True)
    quit()
  print('checked size',k,'total',checks,'sec',time.monotonic()-st,flush=True)
 print('NONE')
