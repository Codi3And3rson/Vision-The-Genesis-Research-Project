from genesis_kernel import Universe
from g050_nand import EDGES,SYMBOL,BITS
from g016_port import token
from itertools import product,combinations
TARGET={a+b+c:('D' if a+b!='GG' and c=='G' else 'G') for a in 'GD' for b in 'GD' for c in 'GD'}

def build(bits,spec,extra=()):
    s9,s10,recv_port,reg_port=spec
    u=Universe(capacity=240,fuel=160)
    for s in ['gamma',SYMBOL[bits[0]],SYMBOL[bits[2]],'delta','delta',SYMBOL[bits[1]],'delta','gamma',s9,s10]:u.new_agent(s)
    for i,(x,y) in enumerate(EDGES):
        if i!=1:u.connect(x,y)
    u.connect((3,recv_port),(9,0))
    u.connect((3,3-recv_port),(10,0))
    u.connect((9,reg_port),(4,1))
    for x,y in extra:u.connect(x,y)
    return u

def run(bits,spec,extra=()):
    u=build(bits,spec,extra)
    original=set(u.agents);hits=[]
    initial=token(u,(4,1))
    while u.active_pairs() and u.tick<120:
        p=u.active_pairs()[0]
        if 3 in p:
            other=next(x for x in p if x!=3)
            hits.append((u.agents[other],other not in original))
        u.rewrite(*p)
    p=u.wires.get((4,1));t=token(u,(4,1))
    return dict(out='G' if t.get('symbol')=='gamma' else 'D' if t.get('symbol')=='delta' else '?',port=t.get('peer_port'),born=p is not None and p[0] not in original, hits=hits,initial=initial,rest=bool(u.active_pairs()),steps=u.tick)

if __name__=='__main__':
 scores=[]
 for spec in product(('gamma','delta'),('gamma','delta'),(1,2),(1,2)):
  u=build('GGG',spec);free=[(a,p) for a,s in u.agents.items() for p in range(3) if a==4 and p<=2 or s!='epsilon' and 0<=p<=2 if (a,p) not in u.wires]
  # due to bad arity expression but all agents gamma/delta
  extra=[()]+[(e,) for e in combinations(free,2)]
  for ex in extra:
   try:r={b+c:run(b+c,spec,ex) for b in BITS for c in 'GD'}
   except Exception:continue
   matches=sum(row['out']==TARGET[k] for k,row in r.items())
   born=sum(row['born'] for row in r.values())
   principal=sum(row['port']==0 for row in r.values())
   hit=sum(len(row['hits'])==1 and row['hits'][0][1] for row in r.values())
   score=(matches,born,principal,hit)
   if matches>=7 and born>=6 and hit==8:
    scores.append((score,spec,ex,''.join(row['out'] for row in r.values()),''.join(str(row['port']) for row in r.values())))
 scores.sort(reverse=True)
 print('top candidates',len(scores));print('\n'.join(map(str,scores[:20])))
