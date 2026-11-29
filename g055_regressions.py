"""Full disjoint regression groups for G-055, with explicit exit accounting."""
import json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
groups={
 'foundation':['test_genesis','test_invariant','test_recovery','test_resilience'],
 'early':['test_assimilation','test_bridge','test_contact','test_exchange','test_explorer','test_functional']+[f'test_g{i:03}' for i in range(11,25)],
 'middle':[f'test_g{i:03}' for i in range(25,31)],
 'recent_A':[f'test_g{i:03}' for i in range(31,37)],
 'recent_B':[f'test_g{i:03}' for i in range(37,43)],
 'recent_C':[f'test_g{i:03}' for i in range(43,56)]}
procs=[]
for key,names in groups.items():
 f=(ROOT/f'G055_REGRESSION_{key}.log').open('w')
 p=subprocess.Popen([sys.executable,'-m','unittest','-q',*names],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
 procs.append((key,p,f))
print('STARTED',[(k,p.pid) for k,p,f in procs],flush=True)
results={};total=0
for key,p,f in procs:
 code=p.wait();f.close()
 log=(ROOT/f'G055_REGRESSION_{key}.log').read_text(errors='replace')
 found=re.findall(r'Ran (\d+) tests?',log);count=int(found[-1]) if found else None
 ok=code==0 and count is not None and '\nOK' in log
 results[key]={'tests':count,'exit_code':code,'status':'PASS' if ok else 'FAIL'}
 print(key,results[key],flush=True)
 (ROOT/'G055_REGRESSION_SUMMARY.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
 if not ok:sys.exit(2)
 total+=count
assert total==1585,('Unexpected total',total)
results['TOTAL']={'tests':total,'status':'PASS'}
(ROOT/'G055_REGRESSION_SUMMARY.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
print('COMPLETE',total,flush=True)
