"""Common-resource construction with externally supplied native selector bit."""
import json,random
from g137_assembly import *
from g136_product import path_to_max

def run():
    cores=json.load(open('g136_cores.json'))['rows'];a,b=cores[0],cores[2];_,rows=candidates(clone(a['min_state']),clone(b['min_state']));rng=random.Random(137002);out=[]
    sel=json.load(open('g136_interfaces.json'))['selectors']
    for choice in sel:
        d,g=choice['variants'];z=clone(d['initial']);p,q=d['gate'];ends=[z.wires[(p,1)],z.wires[(p,2)],z.wires[(q,1)],z.wires[(q,2)]]
        # Parent is first component, densely relabelled in sorted order by combine.
        assert list(sorted(clone(a['min_state']).agents))==list(range(1,15))
        base=[(ends[0],ends[2]),(ends[1],ends[3])];found=None
        for r in rows:
            v=clone(r['initial']);m={int(x):y for x,y in r['mapping'].items()};mapped=[(m[x],i) for x,i in ends]
            x,c,y,e=mapped
            if all(t[0] in v.agents for t in mapped) and v.wires.get(x)==y and v.wires.get(c)==e:
                found=r,mapped;break
        if not found:continue
        r,ends2=found;branches=[]
        for entry in (d,g):
            root=clone(r['initial']);x,c,y,e=ends2;cut(root,x,y);cut(root,c,e);selector=gate(root,ends2,entry['symbol']);assert len(components(root))==1
            # Extra selector IDs occupy previously predicted birth IDs. Recompute all actual birth IDs.
            oldn=r['initial']['next_id'];newn=root.next_id;ren=lambda x:x if x<oldn else newn+x-oldn
            gs=[tuple(sorted(ren(x) for x in p)) for p in r['gates']];mapping={int(x):ren(y) for x,y in r['mapping'].items()};seq=[tuple(r['mixed']),*gs,selector]
            u=clone(root);rules=[];peaks=[len(u.agents)]
            for pair in seq:rules.append(u.rewrite(*pair));peaks.append(len(u.agents))
            assert len(components(u))==2
            target,groups=combine(clone(entry['output']),clone(b['min_state']));assert u.agents=={mapping[x]:s for x,s in target.agents.items()} and u.wires=={(mapping[x],i):(mapping[y],j) for (x,i),(y,j) in target.wires.items()}
            # The selected product's bound is inherited from the selector's output root, not merely recurrent entry.
            upper=entry['root_upper_bound']-2+b['maximum'];peak=len(u.agents);before=u.state()
            for _ in range(2048):
                ps=u.active_pairs();assert ps;u.rewrite(*rng.choice(ps));peak=max(peak,len(u.agents));assert peak<=upper
            branches.append(dict(symbol=entry['symbol'],initial=root.state(),sequence=seq,rules=rules,populations=peaks,output=before,output_mapping=mapping,expected_target=target.state(),output_bound=upper,root_upper_bound=upper+6,observed_peak=peak,post_steps=2048,recurrent_product_ceiling=entry['recurrent_ceiling']+b['maximum'],selector=selector))
        x,y=branches;assert x['initial']['wires']==y['initial']['wires'];assert {i for (i,s),(j,t) in zip(x['initial']['agents'],y['initial']['agents']) if s!=t}==set(x['selector']);out.append(dict(variant=choice['index'],branches=branches));print(choice['index'],[(z['symbol'],z['root_upper_bound'],z['recurrent_product_ceiling']) for z in branches],flush=True)
    return out
if __name__=='__main__':json.dump({'rows':run()},open('g137_selector.json','w'),indent=2)
