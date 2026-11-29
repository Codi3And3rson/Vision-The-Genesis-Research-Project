import subprocess,sys,os,time,re
from pathlib import Path
root=Path(__file__).resolve().parent
base=['test_assimilation','test_bridge','test_contact','test_exchange','test_explorer','test_functional']
groups={
 'foundation':['test_genesis','test_invariant','test_recovery','test_resilience'],
 'early':base+[f'test_g{i:03}' for i in range(11,25)],
 'middle':[f'test_g{i:03}' for i in range(25,31)],
 'recent_A':[f'test_g{i:03}' for i in range(31,37)],
 'recent_B':[f'test_g{i:03}' for i in range(37,43)],
 'recent_C':[f'test_g{i:03}' for i in range(43,53)],
}
procs=[]
for key,names in groups.items():
 f=(root/f'G052_REGRESSION_{key}.log').open('w')
 p=subprocess.Popen([sys.executable,'-m','unittest','-q',*names],cwd=root,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
 procs.append((key,p,f))
print('STARTED',[(k,p.pid) for k,p,_ in procs],flush=True)
total=0
for k,p,f in procs:
 code=p.wait();f.close()
 log=(root/f'G052_REGRESSION_{k}.log').read_text(errors='replace')
 matches=re.findall(r'Ran (\d+) tests?',log)
 print(k,'exit',code,'count',matches[-1] if matches else '?','status',log[-120:],flush=True)
 if code!=0 or not matches:sys.exit(2)
 total+=int(matches[-1])
assert total==1447,('Unexpected test-suite count',total)
print('COMPLETE',total,'tests passed',flush=True)
