"""Run the complete inherited+new test modules in isolated sequential groups, without treating timeouts as PASS."""
import json,re,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
previous=json.loads((ROOT/'g049_regression_groups.json').read_text())
covered=set().union(*(set(g['modules']) for g in previous))
allmods={p.stem for p in ROOT.glob('test*.py')}
assert allmods-covered=={'test_g050'},(len(allmods),allmods-covered,covered-allmods)
result=[]
for info in previous:
 name=info['group']
 modules=list(info['modules']) + (['test_g050'] if name=='recent_C' else [])
 start=time.monotonic()
 print('START',name,len(modules),'modules',flush=True)
 try:
  proc=subprocess.run([sys.executable,'-m','unittest','-q',*modules],cwd=ROOT,
                      capture_output=True,text=True,timeout=240)
  elapsed=round(time.monotonic()-start,2)
  log=proc.stdout+'\n'+proc.stderr
  (ROOT/f'G050_REGRESSION_{name}.log').write_text(log)
  matches=re.findall(r'Ran (\d+) tests?',log)
  count=int(matches[-1]) if matches else None
  ok=proc.returncode==0 and 'OK' in log and count is not None and 'FAILED (' not in log
  item={'group':name,'modules':modules,'tests':count,'passed':ok,
        'returncode':proc.returncode,'duration_seconds':elapsed,
        'log':f'G050_REGRESSION_{name}.log'}
 except subprocess.TimeoutExpired as ex:
  elapsed=round(time.monotonic()-start,2)
  item={'group':name,'modules':modules,'tests':None,'passed':False,
        'reason':'execution_timeout','duration_seconds':elapsed}
 result.append(item)
 (ROOT/'g050_regression_groups.json').write_text(json.dumps(result,indent=2)+'\n')
 print('DONE',name,'pass',item['passed'],'count',item['tests'],'seconds',elapsed,flush=True)
 if not item['passed']:
  print('STOP regression group failed, consult log',flush=True)
  sys.exit(1)
print('ALL PASSED',sum(g['tests'] for g in result),len(result),'groups',flush=True)
