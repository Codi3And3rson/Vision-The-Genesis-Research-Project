"""G-053 restricted 2,112-design local receiver screen.

The sender is the G-050 source. Candidate receivers use two fixed wires,
receiver/register symbol choices, zero/one extra normalizer, an optional second
agent, and up to two extra local edges. This is not exhaustive over all port
nets; graph-isomorphic and no-op spectator variants are NOT deduplicated.
"""
from __future__ import annotations
import itertools,json
from pathlib import Path
from genesis_kernel import Universe
from g050_nand import SYMBOL,EDGES,BITS,EXPECTED
from g016_port import token
ROOT=Path(__file__).resolve().parent

def _probe(word,params,added_edges,cut=False):
    rec,reg,sym9,sym10=params
    u=Universe(capacity=180,fuel=120)
    for sym in ('gamma',SYMBOL[word[0]],rec,reg,'delta',SYMBOL[word[1]],
                'delta','gamma',sym9,*([sym10] if sym10 else [])):
        u.new_agent(sym)
    born_initial=set(u.agents)
    for i,edge in enumerate(EDGES):
        if i!=1:u.connect(*edge)
    u.connect((3,2),(9,0));u.connect((4,1),(9,2))
    for edge in added_edges:u.connect(*edge)
    seen=0
    for i in range(100):
        pairs=u.active_pairs()
        if not pairs:break
        pair=pairs[0]
        if 3 in pair:
            seen+=1
            if cut:
                carrier=next(j for j in pair if j!=3)
                for k in (1,2):
                    q=u.wires.pop((carrier,k),None)
                    if q:u.wires.pop(q)
        u.rewrite(*pair)
    else:return None
    if seen!=1:return None
    ob=token(u,(4,1))
    peer=u.wires.get((4,1))
    return {'observation':ob,'peer_born':bool(peer and peer[0] not in born_initial),
            'peer_aux_free':bool(peer and all((peer[0],k) not in u.wires for k in (1,2))),
            'native_rewrites':u.tick}

def _candidates():
    for rec,reg,sym9,sym10 in itertools.product(('gamma','delta'),
                                                  ('gamma','delta'),
                                                  ('gamma','delta'),
                                                  (None,'gamma','delta','epsilon')):
        params=(rec,reg,sym9,sym10)
        free=[(3,1),(4,0),(4,2),(9,1)]
        if sym10:
            free.extend((10,k) for k in range(1 if sym10=='epsilon' else 3))
        possible=[(a,b) for a,b in itertools.combinations(free,2) if not(a[1]==b[1]==0)]
        yield params,()
        for e in possible:yield params,(e,)
        for e1,e2 in itertools.combinations(possible,2):
            if not(set(e1)&set(e2)):
                yield params,(e1,e2)

def screen():
    counts={'candidate_designs':0,'valid_four_world_pairs':0,
            'exact_aux_invariant':0,'surviving_linked_NAND_witnesses':0,
            'both_terminal_peer_principals':0,
            'both_terminal_peers_native_born':0,
            'both_terminal_peer_auxiliaries_free':0}
    examples=[]
    for params,edges in _candidates():
        counts['candidate_designs']+=1
        try:
            trial={b:(_probe(b,params,edges),_probe(b,params,edges,cut=True)) for b in BITS}
        except (AssertionError,ValueError,RuntimeError,KeyError):continue
        if any(a is None or c is None for a,c in trial.values()):continue
        counts['valid_four_world_pairs']+=1
        exact=all(a['observation']==c['observation'] for a,c in trial.values())
        if exact:counts['exact_aux_invariant']+=1
        if not exact:continue
        obs={b:trial[b][0]['observation'] for b in BITS}
        if any(o.get('status')!='linked' for o in obs.values()):continue
        if any(o['symbol']!=SYMBOL[EXPECTED[b]] for b,o in obs.items()):continue
        counts['surviving_linked_NAND_witnesses']+=1
        if all(o['peer_port']==0 for o in obs.values()):counts['both_terminal_peer_principals']+=1
        if all(trial[b][0]['peer_born'] for b in BITS):counts['both_terminal_peers_native_born']+=1
        if all(trial[b][0]['peer_aux_free'] for b in BITS):counts['both_terminal_peer_auxiliaries_free']+=1
        if len(examples)<12:
            examples.append({'receiver':list(params),'added_edges':[[list(a),list(b)] for a,b in edges],
                             'observations':obs})
    assert counts['candidate_designs']==2112,counts
    return {'objective':'G-053','family':'G050 sender + up to two extra local edges, fixed normalizer pair',
            'restrictions':'Only sampled 9/10-agent receivers with fixed two-wire normalizer; no theorem',
            **counts,'examples':examples}
if __name__=='__main__':
    d=screen()
    (ROOT/'g053_receiver_screen.json').write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in d.items() if isinstance(v,int)},indent=2))
