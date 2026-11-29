"""Fixed common wiring, acquired positive and negative placements; no future input to the attachment."""
import json,random
from collections import Counter
from g142_context import blind_root
from g142_acquire import acquire,outcomes,classify,extend
from g140_fingerprint import rotations
from g135_identity import clone
from g141_match import build
from g138_signals import delayed
from g139_search import classify as native_classify


def run():
    z=json.load(open('g142_acquire.json'));cores={r['id']:r for r in json.load(open('g136_cores.json'))['rows']};old={(r['parent'],r['trial']):r['witness'] for r in json.load(open('g140_reorder.json'))['rows']};choice=json.load(open('g137_selector.json'))['rows'][1];fixed=tuple(tuple(tuple(x) for x in s) for s in z['fixed_signature']);ass=(0,2,1,3);rng=random.Random(142777);rows=[];done=set();pos=[]
    for rr in z['fixed_rows']:
        if rr['split']!='train':continue
        pid=rr['parent'];_,_,trial,j=rr['key'].split(':');w=next(w for k,w,_ in rotations(old[pid,int(trial)]) if k==int(j));u=clone(w['initial']);cand=dict((aa,sig) for sig,aa in acquire(u));
        for r in rr['rows']:
            code=r['outcome'];aa=tuple(r['order']);key=(pid,code)
            if key in done:continue
            if code not in ('0123','0312','mixed','outside'):continue
            done.add(key);assert cand[aa]==fixed;root=blind_root(u,aa,choice,ass);info=dict(parent=pid,source=rr['key'],order=aa,assignment=ass,predicted=code,initial=root.state())
            if code in ('0123','0312'):
                try:
                    death=outcomes(w)
                except AssertionError:w=extend(w);death=outcomes(w)
                c,ks=classify(aa,death);assert c==code
                q=build(cores[pid],w,(rr['key'],0,aa,ks),choice,ass);assert q['initial']==root.state();q['trials']=[delayed(q,rng,d,256) for d in (0,32,128,512)];q['source']=rr['key'];pos.append(q);info.update(status='certified_bounded',daughter_ceiling=q['daughter_ceiling'],root_upper_bound=q['root_upper_bound'])
            else:
                res=native_classify(clone(root),rng,limit=64);info.update(status=res['status'],classification=res)
            rows.append(info);print(pid,code,info['status'],info.get('daughter_ceiling'),flush=True)
    assert len(pos)>=3 and {r['daughter_ceiling'] for r in pos if r['parent']=='72'}=={112,128};assert all(r['resource_signature']==pos[0]['resource_signature'] for r in pos);return dict(rows=rows,realized=pos)
if __name__=='__main__':json.dump(run(),open('g142_pair.json','w'),indent=2)
