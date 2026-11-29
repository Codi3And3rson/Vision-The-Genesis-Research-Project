import json,sys,collections
from g180_research import *
def demo(full=False):
    data=read('g180_results.json');items={r['label']:r for r in read('g174_daughters.json')['rows']};stats=collections.Counter()
    for r in data['hereditary']['rows']:
        c=r['certificate']
        if c is None:continue
        u=Universe.from_state(c['initial']);counts=collections.Counter()
        for p in c['trace']:counts[u.rewrite(*p)]+=1;stats['copy_steps']+=1
        assert u.state()==c['final'] and counts==c['rules'] and not u.active_pairs()
        roots=[a for a,p in free(u)];assert len(roots)==r['copies'];item=items[r['label']];orig=Universe.from_state(item['root']);seen=set()
        for i,a in enumerate(roots):
            code,order=rooted(u,a);assert norm(code)==c['payload_code'] and not seen.intersection(order);seen.update(order)
            v=decode(u,a);assert mapping(orig,v);out=continuation(orig,v,item['trace']);assert norm(out)==r['continuations'][i];stats['decoded_copies']+=1;stats['continuation_steps']+=out['steps']
        assert seen==set(u.agents);stats['copy_certificates']+=1
    for r in data['dual']['examples']+[{'certificate':data['dual']['open_controller']}]:
        c=r['certificate'];u=Universe.from_state(c['initial'])
        for p in c['trace']:u.rewrite(*p);stats['dual_steps']+=1
        assert u.state()==c['final'];stats['dual_certificates']+=1
    if full:assert norm(run())==data
    return dict(replay=dict(stats),experimental_summary={k:v.get('stats',v) for k,v in data.items()},full_regeneration=full,native_decoder=False,controller_renewal=False,exact_reproduction=False)
if __name__=='__main__':print(json.dumps(demo('--full' in sys.argv),indent=2))
