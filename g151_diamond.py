"""Independent native commutation checks, including epsilon erasure."""
import random,itertools,json
from genesis_kernel import Universe,ARITY
from g143_guard import clone,wires
from g151_turnover import ROOT
RULES=[('gamma','gamma'),('delta','delta'),('gamma','delta'),('gamma','epsilon'),('delta','epsilon'),('epsilon','epsilon')]
def check(types,seed):
 rng=random.Random(seed);u=Universe(capacity=64,fuel=64);pairs=[];aux=[]
 for rule in types:
  a,b=[u.new_agent(s) for s in rule];pairs.append((a,b));u.connect((a,0),(b,0));aux.extend((x,i) for x in (a,b) for i in range(1,ARITY[u.agents[x]]+1))
 rng.shuffle(aux)
 while aux:
  a=aux.pop();k=rng.randrange(3)
  if k==0 and aux:u.connect(a,aux.pop())
  elif k==1:u.connect(a,(u.new_agent('gamma'),rng.randrange(3)))
 def run(order):
  v=clone(u);labels={a:('old',a) for a in v.agents};rules={}
  for k in order:
   p=pairs[k];assert p in v.active_pairs();n=v.next_id;rules[k]=v.rewrite(*p)
   for a in p:del labels[a]
   for j,a in enumerate(range(n,v.next_id)):labels[a]=('birth',k,j)
  return ({labels[a]:s for a,s in v.agents.items()},{frozenset(((labels[a],i),(labels[b],j))) for (a,i),(b,j) in wires(v)},rules)
 assert run((0,1))==run((1,0))
def main():
 rows=[]
 for i,(a,b) in enumerate(itertools.product(RULES,repeat=2)):
  for j in range(64):check((a,b),1510000+i*64+j)
  rows.append(dict(rules=[a,b],fixtures=64))
 (ROOT/'g151_diamond.json').write_text(json.dumps(dict(rows=rows),indent=2)+'\n');print('diamond',len(rows),sum(r['fixtures'] for r in rows),flush=True)
if __name__=='__main__':main()
