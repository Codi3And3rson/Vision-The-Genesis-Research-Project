"""Two recurrent outputs from a completely reconstructed finite machine."""
from g184_research import *

def run():
    item=read('g064_results.json')['witnesses'][0];target=Universe.from_state(item['initial']);ref=chain(target,2,184601);machine=Universe.from_state(ref['initial']);z=build(machine,184602,copy=False,inner=ref)
    u=Universe.from_state(z['final']);continuations=[];lineages=[]
    for out in z['stage']['outputs']:
        m=dict(zip(canonical_order(target),out));current=set(out);trace=[];bounds=[len(out),len(out)]
        for i in range(32):
            p=Universe.from_state(item['initial']);before=set(current)
            for a,b in item['pairs']:
                at=u.next_id;st=p.next_id;rule=p.rewrite(a,b);assert u.rewrite(m[a],m[b])==rule;trace.append([m[a],m[b]])
                current.difference_update((m[a],m[b]));current.update(range(at,u.next_id))
                for x,y in zip(range(st,p.next_id),range(at,u.next_id)):m[x]=y
                bounds=[min(bounds[0],len(current)),max(bounds[1],len(current))]
            newmap={int(a):m[b] for a,b in item['mapping'].items()};assert verify_mapping(target,component(u,current),newmap) and not before&current;m=newmap
        continuations.append(dict(trace=trace,bounds=bounds,cycles=32,final_ids=sorted(current)));lineages.append(current)
    assert set(u.agents)==set.union(*lineages,set(z['stage']['inner_archive']))
    print('two',z['n'],z['construct_steps'],z['stage']['inner_steps'],[len(x['trace']) for x in continuations],flush=True)
    return dict(reference=ref,outer=z,continuations=continuations,continuation_final=u.state())
if __name__=='__main__':
    z=run();open('g184_two.json','w').write(json.dumps(z,separators=(',',':'))+'\n')
