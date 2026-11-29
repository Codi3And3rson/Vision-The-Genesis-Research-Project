"""Construct a complete decoder for a certified four-agent recurrent target, then execute it."""
from g184_research import *

def run():
    item=read('g064_results.json')['witnesses'][0];target=Universe.from_state(item['initial']);ref=chain(target,1,184401);machine=Universe.from_state(ref['initial']);z=build(machine,184402,copy=False,inner=ref)
    u=Universe.from_state(z['final']);out=z['stage']['outputs'][0];m=dict(zip(canonical_order(target),out));template=Universe.from_state(item['initial']);p=template;trace=[];bounds=[len(out),len(out)];current=set(out)
    for i in range(32):
        p=Universe.from_state(item['initial']);before=set(current)
        for a,b in item['pairs']:
            at=u.next_id;st=p.next_id;rule=p.rewrite(a,b);assert u.rewrite(m[a],m[b])==rule;trace.append([m[a],m[b]])
            current.difference_update((m[a],m[b]));current.update(range(at,u.next_id))
            for x,y in zip(range(st,p.next_id),range(at,u.next_id)):m[x]=y
            bounds=[min(bounds[0],len(current)),max(bounds[1],len(current))]
        newmap={int(a):m[b] for a,b in item['mapping'].items()};assert verify_mapping(template,component(u,current),newmap) and not before&current;m=newmap
    assert set(u.agents)==current|set(z['stage']['inner_archive'])
    print('renew',z['n'],z['construct_steps'],z['stage']['inner_steps'],len(trace),bounds,flush=True)
    return dict(reference=ref,outer=z,continuation=trace,continuation_final=u.state(),bounds=bounds,cycles=32)
if __name__=='__main__':
    z=run();open('g184_renew.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
