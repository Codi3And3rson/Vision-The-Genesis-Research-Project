"""Independent replay of every recorded native trace and finite normal form."""
import json,collections
from g151_demo import normal_replay,replay,load
from g151_turnover import ROOT

def main():
 rows=load('g151_turnover.json')['rows'];t=[replay(r,z) for r in rows for z in r['trials']];e=load('g151_erasure.json')['rows'];counts=collections.Counter()
 for r in e:
  for k in ('reference','alternate'):counts['capped_steps']+=normal_replay(r['capped'],r[k])
  from g143_guard import clone,cut
  u=clone(r['original']);cut(u,*map(tuple,r['wire']));counts['uncapped_steps']+=normal_replay(u,r['uncapped'])
  assert r['reference']['hist']==r['alternate']['hist'] and r['reference']['empty'] and r['alternate']['empty'] and not r['uncapped']['empty']
 z=dict(trials=t,erasure_cases=len(e),**counts,native_completion_checks=sum(r['native_completion_checks'] for r in t));(ROOT/'g151_verify.json').write_text(json.dumps(z,indent=2)+'\n');print('verified',len(t),len(e),z['native_completion_checks'],dict(counts),flush=True)
if __name__=='__main__':main()
