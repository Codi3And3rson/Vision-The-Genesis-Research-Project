"""Run all 1,494 inherited and G-053 tests in six disjoint groups."""
import subprocess,sys,re,json
from pathlib import Path
root=Path(__file__).resolve().parent
base=['test_assimilation','test_bridge','test_contact','test_exchange','test_explorer','test_functional']
groups={
 'foundation':['test_genesis','test_invariant','test_recovery','test_resilience'],
 'early':base+[f'test_g{i:03}' for i in range(11,25)],
 'middle':[f'test_g{i:03}' for i in range(25,31)],
 'recent_A':[f'test_g{i:03}' for i in range(31,37)],
 'recent_B':[f'test_g{i:03}' for i in range(37,43)],
 'recent_C':[f'test_g{i:03}' for i in range(43,54)]}
procs=[]
for key,names in groups.items():
    f=(root/f'G053_REGRESSION_{key}.log').open('w')
    p=subprocess.Popen([sys.executable,'-m','unittest','-q',*names],cwd=root,
                       stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
    procs.append((key,p,f))
print('STARTED',[(k,p.pid) for k,p,f in procs],flush=True)
total=0;results={}
for key,p,f in procs:
    code=p.wait();f.close()
    log=(root/f'G053_REGRESSION_{key}.log').read_text(errors='replace')
    hits=re.findall(r'Ran (\d+) tests?',log)
    number=int(hits[-1]) if hits else None
    results[key]={'exit_code':code,'tests':number,'status':'PASS' if code==0 and number is not None and '\nOK' in log else 'FAIL'}
    print(key,results[key],flush=True)
    if code!=0 or number is None or '\nOK' not in log:
        (root/'G053_REGRESSION_SUMMARY.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
        sys.exit(2)
    total+=number
assert total==1494,('Unexpected disjoint suite count',total)
results['TOTAL']={'tests':total,'status':'PASS'}
(root/'G053_REGRESSION_SUMMARY.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
print('COMPLETE',total,'tests passed',flush=True)
