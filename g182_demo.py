"""Replay retained certificates and optionally regenerate the full experiment."""
import sys,json,collections
from g182_research import *
from g181_demo import live_continue

def demo(full=False):
    data=read('g182_results.json');items={i['label']:i for i in read('g174_daughters.json')['rows']};stats=collections.Counter()
    for row in data['rows']:
        if 'initial' not in row:continue
        u=Universe.from_state(row['initial']);orig=Universe.from_state(row['original']);initial=set(u.agents);rules=collections.Counter();peak=len(initial)
        for p in row['trace']:
            rules[u.rewrite(*p)]+=1;assert not free(u);peak=max(peak,len(u.agents))
        assert u.state()==row['final'] and rules==row['rules'] and peak==row['peak'];assert not initial&set(u.agents)
        assert set(u.agents)==set(sum(row['outputs'],[]));stats.update(certificates=1,construction_steps=len(row['trace']))
        for outs in row['outputs']:
            assert verify_mapping(orig,component(u,set(outs)),dict(zip(canonical_order(orig),outs)));stats.update(outputs=1,newborn_agents=len(outs))
            if row['label'] in items:stats['continuation_steps']+=live_continue(u,items[row['label']],outs)
        if 'continuation_final' in row:assert u.state()==row['continuation_final']
    schedule=read('g182_schedule.json')
    for row in schedule['rows']:
        u=Universe.from_state(row['initial']);orig=Universe.from_state(items[row['label']]['root']);n=len(orig.agents)
        hits=[]
        for i,p in enumerate(row['trace'],1):
            u.rewrite(*p);assert not free(u)
            if len(u.agents)==n and mapping(orig,u):hits.append(i)
        assert u.state()==row['final'] and hits==([row['hit']] if row['hit'] is not None else [])
        stats.update(schedule_certificates=1,schedule_steps=len(row['trace']))
    if full:
        from g182_schedule import run as schedule_run
        assert norm(run())==data and norm(schedule_run())==schedule
    return dict(experiment=data['stats'],schedule=schedule['stats'],replay=dict(stats),full_regeneration=full,uniform_decoder=True,newborn_outputs=True,closed_context=True,autonomous_schedule=False,controller_renewal=False,exact_reproduction=False)
if __name__=='__main__':print(json.dumps(demo('--full' in sys.argv),indent=2))
