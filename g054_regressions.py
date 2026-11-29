"""Run full inherited/new unittest suites in six non-overlapping subprocesses."""
from __future__ import annotations
import json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
base=['test_assimilation','test_bridge','test_contact','test_exchange','test_explorer','test_functional']
groups={
 'foundation':['test_genesis','test_invariant','test_recovery','test_resilience'],
 'early':base+[f'test_g{i:03}' for i in range(11,25)],
 'middle':[f'test_g{i:03}' for i in range(25,31)],
 'recent_A':[f'test_g{i:03}' for i in range(31,37)],
 'recent_B':[f'test_g{i:03}' for i in range(37,43)],
 'recent_C':[f'test_g{i:03}' for i in range(43,55)],
}
procs=[]
for key,names in groups.items():
 log=(ROOT/f'G054_REGRESSION_{key}.log').open('w')
 proc=subprocess.Popen([sys.executable,'-m','unittest','-q',*names],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
 procs.append((key,proc,log))
print('STARTED',[(key,p.pid) for key,p,f in procs],flush=True)
result={};total=0
for key,p,f in procs:
 code=p.wait();f.close()
 content=(ROOT/f'G054_REGRESSION_{key}.log').read_text(errors='replace')
 m=re.findall(r'Ran (\d+) tests?',content)
 count=int(m[-1]) if m else None
 ok=code==0 and count is not None and '\nOK' in content
 result[key]={'tests':count,'exit_code':code,'status':'PASS' if ok else 'FAIL'}
 print(key,result[key],flush=True)
 if not ok:
  (ROOT/'G054_REGRESSION_SUMMARY.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
  sys.exit(2)
 total+=count
assert total==1556,('Unexpected regression count',total)
result['TOTAL']={'status':'PASS','tests':total}
(ROOT/'G054_REGRESSION_SUMMARY.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print('COMPLETE',total,flush=True)
