"""Run inherited Genesis suites in five disjoint groups and keep exact logs."""
from __future__ import annotations
import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=json.loads((ROOT/'g050_regression_groups.json').read_text())

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--group',choices=[x['group'] for x in BASE]);args=parser.parse_args()
    results=[]
    for group in BASE:
        if args.group and group['group']!=args.group:continue
        name=group['group']
        modules=list(group['modules'])
        if name=='recent_C':modules.append('test_g051')
        print('START',name,len(modules),'modules',flush=True)
        start=time.monotonic()
        try:
            p=subprocess.run([sys.executable,'-m','unittest','-q',*modules],cwd=ROOT,
                             stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                             text=True,timeout=240)
            raw=p.stdout
            code=p.returncode
        except subprocess.TimeoutExpired as exc:
            raw=(exc.stdout or b'').decode('utf-8','replace') if isinstance(exc.stdout,bytes) else (exc.stdout or '')
            code=124
        duration=round(time.monotonic()-start,2)
        (ROOT/f'G051_REGRESSION_{name}.log').write_text(raw)
        m=re.search(r'Ran (\d+) tests? in',raw)
        n=int(m.group(1)) if m else None
        ok=code==0 and n is not None and re.search(r'^OK\s*$',raw,re.M) is not None
        result=dict(group=name,modules=modules,tests=n,passed=ok,returncode=code,
                    duration_seconds=duration,log=f'G051_REGRESSION_{name}.log')
        results.append(result)
        (ROOT/'g051_regression_groups.json').write_text(json.dumps(results,indent=2)+'\n')
        print('RESULT',name,ok,n,'seconds',duration,flush=True)
        if not ok:sys.exit(2)
    if not args.group:
        assert len(results)==5
        assert sum(x['tests'] for x in results)==1423
        assert all(x['passed'] for x in results)
    print('COMPLETE',sum(x['tests'] or 0 for x in results),flush=True)
if __name__=='__main__':main()
