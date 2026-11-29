"""G-056 disjoint complete inherited + new regression groups."""
from __future__ import annotations
import json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
GROUPS={
 'foundation':['test_genesis','test_invariant','test_recovery','test_resilience'],
 'early':['test_assimilation','test_bridge','test_contact','test_exchange','test_explorer','test_functional']+[f'test_g{i:03}' for i in range(11,25)],
 'middle':[f'test_g{i:03}' for i in range(25,31)],
 'recent_A':[f'test_g{i:03}' for i in range(31,37)],
 'recent_B':[f'test_g{i:03}' for i in range(37,43)],
 'recent_C':[f'test_g{i:03}' for i in range(43,57)],
}
procs=[]
for key,names in GROUPS.items():
 out=(ROOT/f'G056_REGRESSION_{key}.log').open('w')
 p=subprocess.Popen([sys.executable,'-m','unittest','-q',*names],cwd=ROOT,stdout=out,stderr=subprocess.STDOUT)
 procs.append((key,p,out))
print('STARTED',[(key,p.pid) for key,p,_ in procs],flush=True)
res={};total=0
for key,p,out in procs:
 code=p.wait();out.close();log=(ROOT/f'G056_REGRESSION_{key}.log').read_text(errors='replace')
 found=re.findall(r'Ran (\d+) tests?',log);count=int(found[-1]) if found else None
 passed=bool(code==0 and count is not None and '\nOK' in log)
 res[key]={'tests':count,'exit_code':code,'status':'PASS' if passed else 'FAIL'}
 print('GROUP',key,res[key],flush=True)
 (ROOT/'G056_REGRESSION_SUMMARY.json').write_text(json.dumps(res,indent=2,sort_keys=True)+'\n')
 if not passed:sys.exit(1)
 total+=count
assert total==1626,('Unexpected test count',total)
res['TOTAL']={'tests':total,'status':'PASS'}
(ROOT/'G056_REGRESSION_SUMMARY.json').write_text(json.dumps(res,indent=2,sort_keys=True)+'\n')
print('COMPLETE',total,flush=True)
