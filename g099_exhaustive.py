from g099_burst import *

def templates():
    """Exact six-agent family with two fixed auxiliary orientations (2,1).
    The gamma and delta cleaners attach to the same initial mixed pair or
    to separate pairs. All remaining ten auxiliary ports have arbitrary
    partial matching. All generation occurs before native execution.
    """
    seen=set()
    for j in (2,4):
        v=burst_base(('delta','gamma'));v.connect((1,2),(5,0));v.connect((j,1),(6,0))
        for es in matchings(free(v),True):
            u=fork(v)
            for a,b in es:u.connect(a,b)
            if len(rooted(u,1)[1])!=6:continue
            k=canon(u)
            if k not in seen:seen.add(k);yield u,j

def experiment():
    rows=[];counts=Counter();per=Counter();strict=[];overlap=0;prior={canon(Universe.from_state(r['initial'])) for r in load('g099_burst_6.json')['rows']}
    for u,j in templates():
        b=burst(u);counts[b['status']]+=1;per[f'{j}:{b["status"]}']+=1;overlap+=canon(u) in prior
        row=dict(initial=u.state(),template=j,status=b['status'])
        if b['status'] in ('strict_return','strict_handoff'):
            row.update(local=b,classification=classify(u.state()));strict.append(row)
        rows.append(row)
    out=dict(counts=dict(counts),per_template=dict(per),overlap_sample=overlap,rows=rows,strict=strict);save('g099_exhaustive.json',out);print(len(rows),counts,per,overlap,Counter(r['classification']['status'] for r in strict),flush=True)
if __name__=='__main__':experiment()
