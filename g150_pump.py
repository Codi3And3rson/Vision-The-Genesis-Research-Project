"""Native realization of positive predecessor-closed growth ideals."""
import json
from pathlib import Path
from g143_guard import clone
from g134_demo import mapped
from g135_identity import State

def unfold(w,K):
    root=clone(w['initial']);u=clone(root);template=clone(root);mp={int(a):b for a,b in w['mapping'].items()};ids={a:a for a in root.agents};token={a:('initial',a) for a in root.agents};birth=[];out={}
    for p in w['trace']:
        n=template.next_id;template.rewrite(*p);birth.append(list(range(n,template.next_id)))
    for k in range(K):
        for j,p in enumerate(w['trace']):
            x,y=sorted(ids[a] for a in p);out[k,j]=frozenset((token[x],token[y]));n=u.next_id;u.rewrite(x,y);del token[x],token[y]
            for i,a in enumerate(birth[j]):ids[a]=n+i;token[n+i]=('birth',k,j,i)
        ids={a:ids[b] for a,b in mp.items()};assert mapped(root,u,ids)
    return out

def main():
    rows=json.loads(Path('g150_compartment.json').read_text())['rows'];out=[]
    for r in rows:
        if not r['gain']:continue
        w=r['witness'];s=State(w['initial']);ev=unfold(w,16);p0=len(s.u.agents);ideal=set(r['ideal']);steps=0
        for e,p in ev.items():
            if e[1] not in ideal:continue
            assert p in s.active(),(r['group'],r['id'],e);s.step(s.active()[p],e);steps+=1
        assert len(s.u.agents)==p0+16*r['gain'];out.append(dict(group=r['group'],id=r['id'],initial=p0,gain=r['gain'],periods=16,steps=steps,final=len(s.u.agents)))
    Path('g150_pump.json').write_text(json.dumps(dict(rows=out),indent=2)+'\n');print('pump',len(out),sum(r['steps'] for r in out),sum(r['final']-r['initial'] for r in out),flush=True)
if __name__=='__main__':main()
