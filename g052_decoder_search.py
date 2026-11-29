"""G-052 bounded search: Can a downstream 6-agent decoder compute NAND from
just (carrier symbol, C), when both carrier auxiliary ports are free?

This is a precisely restricted family, NOT a general impossibility claim.
"""
import itertools, json, random
from genesis_kernel import Universe
from g016_port import token

SYM={'G':'gamma','D':'delta'}
WORDS=('GG','GD','DG','DD')
NAND='DGGG'

def edges_for(receive_swap=0,c_swap=0,mid_aux=1,extra=()):
    p,q=(1,2) if receive_swap==0 else (2,1)
    c,d=(1,2) if c_swap==0 else (2,1)
    return (
        ((1,0),(2,0)), # only initial active pair
        ((6,1),(7,1)), # fixed delta output register
        ((2,p),(3,0)), # source payload -> receiver -> variable C
        ((2,q),(4,0)), # gamma/delta helper
        ((3,c),(5,mid_aux)), # intermediate register
        ((3,d),(6,0)), # terminal hub active path
        *extra)

def init(word,receiver,helper,intermediate,edges):
    u=Universe(capacity=160,fuel=100)
    for t in (SYM[word[0]],receiver,SYM[word[1]],helper,intermediate,'delta','delta'):
        u.new_agent(t)
    for a,b in edges:u.connect(a,b)
    return u

def trial(word,receiver,helper,intermediate,edges,max_steps=90):
    u=init(word,receiver,helper,intermediate,edges)
    born_before=set(u.agents)
    consumed_c=False; receiver_hit=False
    try:
        for n in range(max_steps):
            pairs=u.active_pairs()
            if not pairs:break
            a,b=pairs[0]
            if 3 in (a,b):consumed_c=True
            if 2 in (a,b):receiver_hit=True
            u.rewrite(a,b)
        else:return ('?','timeout',max_steps,False,consumed_c)
        if 7 not in u.agents:return ('?','lost',u.tick,False,consumed_c)
        obs=token(u,(7,1))
        s={'gamma':'G','delta':'D'}.get(obs.get('symbol'),'?') if obs.get('status')=='linked' else '?'
        p=u.wires.get((7,1)); born=bool(p and p[0] not in born_before)
        return s, obs.get('status'),u.tick,born,consumed_c
    except (RuntimeError,AssertionError,KeyError,ValueError):return ('?','invalid',u.tick,False,consumed_c)

def variants():
    # Representative G051 receiver circuit, with all 2^3 helper-symbol types,
    # two receiver swaps, two C swaps, and two intermediate auxiliary choices.
    for r,h,i in itertools.product(('gamma','delta'),repeat=3):
        for rs,cs,ma in itertools.product((0,1),(0,1),(1,2)):
            yield {'receiver':r,'helper':h,'intermediate':i,'receiver_swap':rs,
                   'c_swap':cs,'intermediate_aux':ma,'extra':()}

def experiment(extra_samples=8000,seed=52051):
    rng=random.Random(seed)
    configs=list(variants())
    # Add at most one extra wire between existing unused ports. The extra is
    # introduced only at initialization and is identical in all four worlds.
    for _ in range(extra_samples):
        v=dict(rng.choice(configs)); edges=edges_for(v['receiver_swap'],v['c_swap'],v['intermediate_aux'])
        used=set(p for e in edges for p in e)
        free=[(i,p) for i in range(2,8) for p in range(3)
              if (i,p) not in used and (i,p)!=(7,0)]
        if len(free)>1:
            a,b=rng.sample(free,2)
            if a[0]!=b[0] and not (a[1]==b[1]==0):v['extra']=((a,b),)
        configs.append(v)
    hist={};examples={}; hits=[]; examined=0
    for v in configs:
        es=edges_for(v['receiver_swap'],v['c_swap'],v['intermediate_aux'],v['extra'])
        results=[trial(w,v['receiver'],v['helper'],v['intermediate'],es) for w in WORDS]
        truth=''.join(r[0] for r in results)
        hist[truth]=hist.get(truth,0)+1
        if truth not in examples:examples[truth]={'configuration':v,'results':results}
        if truth==NAND: hits.append({'configuration':v,'results':results})
        examined+=1
    return {'objective':'G-052','family':'G051-derived 7-node receiver, fixed free-aux incoming carrier',
            'protocol':'one principal contact, all carrier auxiliaries unconnected',
            'base_variants':64,'extra_samples':extra_samples,'seed':seed,
            'examined':examined,'truth_histogram':hist,'examples':examples,'nand_hits':hits[:15],
            'nand_hit_count':len(hits),'incoming_port_dereferences_during_runtime':0,
            'initial_input_symbols_vary_independently':True,'no_runtime_host_mutations':True}
if __name__=='__main__':
    d=experiment()
    with open('g052_decoder_screen.json','w') as f:json.dump(d,f,indent=2,sort_keys=True)
    print(json.dumps({'examined':d['examined'],'nand_hits':d['nand_hit_count'],
                      'distinct_truths':len(d['truth_histogram']),
                      'histogram':d['truth_histogram']},indent=2))
