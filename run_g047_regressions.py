import subprocess,sys,time,json
from pathlib import Path
root=Path(__file__).resolve().parent
pre=['test_genesis','test_explorer','test_invariant','test_resilience','test_recovery','test_functional','test_contact','test_exchange','test_bridge','test_assimilation']
groups=[
 ('early',pre+[f'test_g{i:03}' for i in range(11,21)]),
 ('middle',[f'test_g{i:03}' for i in range(21,27)]),
 ('recent_A',[f'test_g{i:03}' for i in range(27,33)]),
 ('recent_B',[f'test_g{i:03}' for i in range(33,39)]),
 ('recent_C',[f'test_g{i:03}' for i in range(39,48)]),
]
summary=[]
for name,mods in groups:
    print('RUNNING',name,len(mods),flush=True)
    tic=time.time()
    try:
        r=subprocess.run([sys.executable,'-m','unittest','-q',*mods],cwd=root,text=True,capture_output=True,timeout=180)
        s=r.stderr+r.stdout
        (root/f'G047_REGRESSION_{name}.log').write_text(s)
        last=[x.strip() for x in s.splitlines() if 'Ran ' in x or x.startswith('OK') or x.startswith('FAILED')]
        print(name,'returncode',r.returncode,'elapsed',round(time.time()-tic,2),'last',last[-3:],flush=True)
        summary.append({'group':name,'returncode':r.returncode,'seconds':round(time.time()-tic,2),'last':last[-3:]})
    except subprocess.TimeoutExpired:
        summary.append({'group':name,'timeout':180})
        print(name,'TIMEOUT',flush=True)
    (root/'G047_REGRESSION_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
print('FINAL',json.dumps(summary),flush=True)
