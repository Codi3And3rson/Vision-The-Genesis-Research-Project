import sys
from g151_turnover import *
from g139_search import classify
from g106_flow import canon
cores=load('g136_cores.json')['rows']; data=load('g144_branches.json');rng=random.Random(152)
counts=collections.Counter();good=[];retiregood=[];allrows=[]
for c in cores:
 u=clone(c['min_state']); seen=set();n=0
 for j in range(256):
  if present(u):
   order=present(u)[0];key=canon(u)
   if key not in seen and n<18:
    seen.add(key);n+=1;rows=[]
    for idx,m in enumerate(MATCHES):
     p=clone(u)
     for a in order:
      if (a,0) in p.wires:cut(p,(a,0),p.wires[a,0])
     for a,b in m:p.connect((order[a],0),(order[b],0))
     v,mp,rr,pp,rp,g,k=install(p,order,data);retire(v,rr,1);pr=contract(v,set(pp+rp));ids={a for a,s in data['resource']['agents']};ppr=sub(pr,set(pr.agents)-ids);norm=normalize(ppr,152+idx,512)
     # bounded classification of bare parent
     z=classify(clone(p),random.Random(152),limit=64)
     rows.append(dict(branch=idx,normalizes=norm['empty'],status=z['status'],certificate=z));counts[(idx,norm['empty'],z['status'])]+=1
    allrows.append(dict(parent=c['id'],frontier=j,state=u.state(),order=order,branches=rows))
    if all(r['normalizes'] for r in rows):
     retiregood.append(dict(parent=c['id'],frontier=j,state=u.state(),order=order,branches=rows));
     if sum(r['status']=='bounded' for r in rows)>=2:good.append(retiregood[-1]);print('multi bounded',c['id'],j,[r['status'] for r in rows],flush=True)
  u.rewrite(*rng.choice(u.active_pairs()))
 print(c['id'],n,len(retiregood),len(good),flush=True)
json.dump(dict(counts={str(k):v for k,v in counts.items()},retiregood=retiregood,good=good,rows=allrows),open('g152_survey.json','w'));print(counts,flush=True)
