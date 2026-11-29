"""G-011 repeated-damage challenge on short-lived causal-transduction candidates.

Ablation removes one non-interface node at a checkpoint. The host experiments
with resources, but supplies no special repair action. Every recovery claim is
compared to separate no-resource and no-contact branches; it must restore a
non-destructive two-input response, not merely survive.
"""
import json,argparse
from pathlib import Path
from genesis_bridge import BridgeWorld, seed_141,INPUT,OUTPUT
from genesis_resilience import apply_intervention
from genesis_kernel import digest,canonical
from g011_causal import one_pulse,screen as causal_screen


def damage_state(state,node):
    x=BridgeWorld.load(state)
    if node not in x.u.agents or node in (INPUT[0],OUTPUT[0]):return None
    x.u=apply_intervention(x.u,{'kind':'remove_node','node':node})
    for p in list(x.marks):
        if p[0] not in x.u.agents:del x.marks[p]
    for n in list(x.locations):
        if n not in x.u.agents:del x.locations[n]
    x.validate()
    return x.state()


def functional(state):
    a=one_pulse(state,'gamma');b=one_pulse(state,'delta')
    sham=one_pulse(state,'gamma',supply=False)
    off=one_pulse(state,'gamma',contact=False)
    return (a['after']['present'] and b['after']['present'] and
           a['after']!=b['after'] and a['after']!=sham['after'] and
           a['after']!=off['after'] and a['near_mixed']>0 and b['near_mixed']>0)


def check_one(damage,seed):
    start=BridgeWorld.setup(seed_141(),damage,seed).state()
    state=start
    results=[]
    for checkpoint in (1,2):
        state=one_pulse(state,'gamma')['state']
        if not functional(state):continue
        for node in sorted(BridgeWorld.load(state).u.agents):
            bad=damage_state(state,node)
            if bad is None or functional(bad):continue
            for symbol in ('gamma','delta','epsilon'):
                restoration=one_pulse(bad,symbol)
                sham=one_pulse(bad,symbol,supply=False)
                off=one_pulse(bad,symbol,contact=False)
                restored=functional(restoration['state'])
                sham_restored=functional(sham['state'])
                off_restored=functional(off['state'])
                qualified=(restored and not sham_restored and not off_restored and
                           restoration['near_mixed']>0)
                results.append({'checkpoint':checkpoint,'removed_node':node,'symbol':symbol,
                                'function_lost':True,'restored':restored,'qualified':qualified,
                                'sham_restored':sham_restored,'off_restored':off_restored,
                                'restoration_mixed':restoration['near_mixed'],
                                'restored_state_hash':digest(restoration['state'])})
    return results


def screen():
    sources=[]
    for start in (0,256):
        s=causal_screen(start=start,seeds=256)
        sources.extend([[r['damage'],r['seed']] for r in s['positive']])
    rows=[]
    for damage,seed in sources:
        for r in check_one(damage,seed):rows.append({'damage':damage,'seed':seed,**r})
    return {'parameters':{'source_candidates':sources,'checkpoints':[1,2],
                          'resource_symbols':['gamma','delta','epsilon']},
            'counts':{'source_candidates':len(sources), 'injured_functional_trials':len(rows),
                      'qualified_recoveries':sum(x['qualified'] for x in rows),
                      'restored_without_full_controls':sum(x['restored'] for x in rows)},
            'positive':[r for r in rows if r['qualified']], 'rows':rows}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',default='damage_screen.json');a=p.parse_args()
    z=screen();z['checksum']=digest(z)
    Path(a.output).write_text(json.dumps(z,indent=2,sort_keys=True)+'\n')
    print('G011_DAMAGE',canonical(z['counts']))
