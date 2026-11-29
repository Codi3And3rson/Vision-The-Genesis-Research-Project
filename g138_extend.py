import json,random
from g138_stages import prepend,delayed
if __name__=='__main__':
    rng=random.Random(138003);r=json.load(open('g138_stages.json'))['rows'][-1];out=[];stats=[]
    for k in range(4):
        st,bs=prepend(r,rng,100000);stats.append(st);print(k,st,'best',bs[0]['surviving_count'] if bs else None,flush=True)
        if not bs:break
        r=bs[0];r['trials']=[delayed(r,rng,d) for d in (0,32,128,512,1024)];out.append(r)
    json.dump(dict(rows=out,search=stats),open('g138_extend.json','w'),indent=2)
