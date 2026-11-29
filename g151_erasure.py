"""Single-strand retirement and uncapped injury controls; unchanged kernel."""
import json,random,collections
from g151_turnover import load,normalize,ROOT
from g143_guard import clone,wires,cut

def cap(u,edge):
 v=clone(u);a,b=edge;cut(v,a,b)
 for p in (a,b):v.connect(p,(v.new_agent('epsilon'),0))
 return v

def main():
 rows=[];rng=random.Random(15155)
 for c in load('g136_cores.json')['rows']:
  u=clone(c['min_state']);states=[(0,u.state(),wires(u))]
  for j in range(1,129):
   u.rewrite(*rng.choice(u.active_pairs()))
   if j%16==0:states.append((j,u.state(),rng.sample(wires(u),3)))
  for j,st,edges in states:
   u=clone(st)
   for edge in edges:
    v=cap(u,edge);seed=rng.randrange(2**32);a=normalize(v,seed);b=normalize(v,seed+1);assert a['empty'] and b['empty'] and a['hist']==b['hist']
    x=clone(u);cut(x,*edge);control=normalize(x,seed);assert not control['empty'] and not clone(control['terminal']).active_pairs()
    rows.append(dict(parent=c['id'],frontier=j,wire=edge,original=st,capped=v.state(),reference=a,alternate=b,uncapped=control,seed=seed,upper=len(v.agents)+2*a['hist'].get('gamma-delta',0)))
  print(c['id'],len(rows),flush=True)
 (ROOT/'g151_erasure.json').write_text(json.dumps(dict(rows=rows),indent=2)+'\n')
if __name__=='__main__':main()
