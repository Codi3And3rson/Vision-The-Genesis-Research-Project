"""Run disjoint inherited and G-049 test modules. No kernel modifications."""
import json,re,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PRE=['test_genesis','test_explorer','test_invariant','test_resilience','test_recovery',
     'test_functional','test_contact','test_exchange','test_bridge','test_assimilation']
GROUPS=[('early',PRE+[f'test_g{i:03}' for i in range(11,21)]),
        ('middle',[f'test_g{i:03}' for i in range(21,27)]),
        ('recent_A',[f'test_g{i:03}' for i in range(27,33)]),
        ('recent_B',[f'test_g{i:03}' for i in range(33,39)]),
        ('recent_C',[f'test_g{i:03}' for i in range(39,50)])]

def main():
    results=[]
    for label,modules in GROUPS:
        print('G049 START',label,len(modules),'modules',flush=True)
        start=time.monotonic()
        try:
            process=subprocess.run([sys.executable,'-m','unittest','-q',*modules],
                                   cwd=ROOT,capture_output=True,text=True,timeout=210)
            output=process.stdout+process.stderr
            (ROOT/f'G049_REGRESSION_{label}.log').write_text(output)
            matches=re.findall(r'Ran\s+(\d+)\s+tests?',output)
            ran=int(matches[-1]) if matches else None
            passed=bool(re.search(r'(?m)^OK\s*$',output)) and process.returncode==0
            r={'group':label,'modules':modules,'tests':ran,
               'passed':passed,'returncode':process.returncode,
               'duration_seconds':round(time.monotonic()-start,2),
               'log':f'G049_REGRESSION_{label}.log'}
        except subprocess.TimeoutExpired as e:
            r={'group':label,'modules':modules,'passed':False,'timed_out':True,
               'duration_seconds':round(time.monotonic()-start,2)}
        results.append(r)
        print('G049 FINISH',label,r,flush=True)
        (ROOT/'g049_regression_groups.json').write_text(json.dumps(results,indent=2)+'\n')
    if all(r['passed'] for r in results):
        print('G049 ALL TESTS PASSED',sum(r['tests'] for r in results),flush=True)
        return 0
    print('G049 INCOMPLETE OR FAILED',flush=True)
    return 1

if __name__=='__main__':raise SystemExit(main())
