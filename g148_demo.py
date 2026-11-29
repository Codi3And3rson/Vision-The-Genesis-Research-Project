"""Standard-library native reproduction of one higher-degree cover and two path readouts."""
import json,random
from pathlib import Path
from genesis_kernel import Universe
from g134_demo import reference,mapped
ROOT=Path(__file__).resolve().parent

def load(f):return json.loads((ROOT/f).read_text())
def main():
    r=next(r for r in load('g148_cover.json')['representatives'] if r['id']=='264' and r['mode']=='symmetric');c=next(r for r in load('g148_certify.json')['rows'] if r['id']=='264' and r['mode']=='symmetric');w=r['witness'];N=c['initial'];u=Universe.from_state(w['initial']);v=Universe.from_state(w['initial'])
    for p in w['trace']:v.rewrite(*p)
    assert mapped(u,v,{int(a):b for a,b in w['mapping'].items()})
    _,peak=reference(dict(witness=w,initial_population=N),16);rng=random.Random(148);mx=N;mn=N;old=set(u.agents);turn=None
    for j in range(4096):
        opts=u.active_pairs();assert opts;u.rewrite(*rng.choice(opts));n=len(u.agents);assert c['minimum']<=n<=c['maximum'];mx=max(mx,n);mn=min(mn,n)
        if turn is None and not old.intersection(u.agents):turn=j+1
    rows=[]
    for bit in (0,1):
        a=next(a for a in load('g148_readout.json')['rows'] if a['parent']=='264' and a['edge']==11 and a['bit']==bit);z=Universe.from_state(a['root']);pmax=len(z.agents)
        assert (a['voltage']&a['mask']).bit_count()%2==bit
        for q in a['trace']:z.rewrite(*q);pmax=max(pmax,len(z.agents));assert len(z.agents)<=a['bound']
        out=Universe.from_state(a['output']);assert (z.agents,z.wires)==(out.agents,out.wires);rows.append(dict(bit=bit,branch=a['branch'],native_steps=len(a['trace']),prepared_root_bound=a['bound'],observed_peak=pmax,resource_recurrent_ceiling=(128,112)[bit]))
    print(json.dumps(dict(parent='264',degree=3,monodromy_group='S3',deck_size=1,initial=N,period=len(w['trace']),minimum=c['minimum'],maximum=c['maximum'],reference_peak=peak,random_steps=4096,random_minimum=mn,random_peak=mx,initial_agents_consumed_at=turn,readouts=rows),indent=2))
if __name__=='__main__':main()
