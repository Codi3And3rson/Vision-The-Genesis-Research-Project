"""Standard-library native replay: identical fixed interface, different phase outputs."""
import json
from pathlib import Path
from g141_demo import replay
from genesis_kernel import Universe
ROOT=Path(__file__).resolve().parent

def main():
    z=json.loads((ROOT/'g142_pair.json').read_text());r=z['realized'];assert len(r)==3;assert all(x['resource_signature']==r[0]['resource_signature'] and x['assignment']==r[0]['assignment'] for x in r)
    out=[replay(x,1024) for x in r];assert {x['daughter_ceiling'] for x in out if x['parent']=='72'}=={112,128}
    bad=[]
    for x in z['rows']:
        if x['status']!='growth':continue
        u=Universe.from_state(x['initial']);q=x['classification'];
        for p in q['prefix']:u.rewrite(*p)
        n=len(u.agents)
        for p in q['pump']:u.rewrite(*p)
        assert len(u.agents)==n+16;bad.append(dict(parent=x['parent'],prefix=len(q['prefix']),pump=len(q['pump']),increase=16))
    print(json.dumps(dict(matched_interface_replays=out,blind_growth_replays=bad),indent=2))
if __name__=='__main__':main()
