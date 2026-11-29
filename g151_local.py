"""Exhaustive local retirement-channel truth table and prescribed event orders."""
import itertools,json
from genesis_kernel import Universe
from g143_guard import clone,wires
from g144_conditional import MATCHES
from g151_turnover import ROOT

def fixture(m,bits):
 u=Universe(capacity=128,fuel=128);a=[u.new_agent('delta') for _ in range(4)];rs=[[u.new_agent('delta') for _ in range(2)] for _ in a];p=[[u.new_agent('gamma') for _ in range(2)] for _ in a];f=[u.new_agent('gamma') for _ in a];e=[u.new_agent('epsilon') for _ in a];expected=[];special=[]
 for i in range(4):
  r,s=rs[i];u.connect((a[i],1),(r,0));u.connect((a[i],2),(s,0));u.connect((r,1),(p[i][0],1));u.connect((r,2),(f[i],1));u.connect((s,1+bits[i]),(p[i][1],1));u.connect((s,2-bits[i]),(e[i],0))
 for i,j in m:
  u.connect((a[i],0),(a[j],0));special.extend([tuple(sorted((a[i],a[j]))),tuple(sorted((rs[i][0],rs[j][0]))),tuple(sorted((rs[i][1],rs[j][1])))])
  expected.extend([((p[i][0],1),(p[j][0],1)),((f[i],1),(f[j],1))])
  if bits[i]==bits[j]:expected.extend([((p[i][1],1),(p[j][1],1)),((e[i],0),(e[j],0))])
  else:expected.extend([((p[i][1],1),(e[j],0)),((p[j][1],1),(e[i],0))])
 return u,set(special),{frozenset(w) for w in expected}

def check(m,bits):
 u,pending,expected=fixture(m,bits);leaves=steps=0
 def walk(v,p):
  nonlocal leaves,steps
  if not p:
   assert {frozenset(w) for w in wires(v)}==expected;leaves+=1;return
  opts=set(v.active_pairs())&p;assert opts
  for q in opts:
   w=clone(v);assert w.rewrite(*q)=='delta-delta';steps+=1;walk(w,p-{q})
 walk(u,pending);assert leaves==80
 return dict(matching=m,orientation=bits,cut_pairs=sum(bits[i]!=bits[j] for i,j in m),orders=leaves,tree_steps=steps)
def main():
 rows=[check(m,bits) for m in MATCHES for bits in itertools.product((0,1),repeat=4)];(ROOT/'g151_local.json').write_text(json.dumps(dict(rows=rows),indent=2)+'\n');print('local',len(rows),sum(r['orders'] for r in rows),sum(r['tree_steps'] for r in rows),flush=True)
if __name__=='__main__':main()
