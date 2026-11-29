"""Bounded 2^7 cut-screen of the G050 NAND sender: native carrier type
at first receiver contact, before any receiver interaction occurs.
"""
import itertools,json
from g050_nand import initialize,EDGES,EXPECTED,BITS

def probe(bits,cuts):
    u,roles=initialize(bits,cuts=cuts,fuel=120,capacity=192)
    orig=set(u.agents)
    for k in range(100):
        pairs=u.active_pairs()
        if not pairs: return {'status':'no_delivery','rewrites':k}
        for pair in pairs:
            if roles['receiver'] in pair:
                other=pair[0] if pair[1]==roles['receiver'] else pair[1]
                return {'status':'delivered','type':u.agents[other],
                        'native_born':other not in orig,
                        'aux_peers':[[list(u.wires[(other,p)]) if (other,p) in u.wires else None] for p in (1,2)],
                        'occupied_aux_count':sum((other,p) in u.wires for p in (1,2)),
                        'rewrites_before_receipt':k}
        a,b=pairs[0]
        try:u.rewrite(a,b)
        except RuntimeError:return {'status':'resource_exhausted','rewrites':k}
    return {'status':'rewrite_limit','rewrites':100}

def experiment():
    maskable=(1,2,3,5,6,7,8)
    variants=[]
    for flags in itertools.product((False,True),repeat=len(maskable)):
        cuts=[i for i,b in zip(maskable,flags) if b]
        trials={b:probe(b,cuts) for b in BITS}
        success=all(trials[b].get('status')=='delivered' and trials[b].get('native_born')
                    and trials[b].get('type')==('gamma' if EXPECTED[b]=='G' else 'delta') for b in BITS)
        max_aux=max((trials[b].get('occupied_aux_count',-1) for b in BITS))
        variants.append({'cuts':cuts,'all_four_correct_native_carriers':success,
                         'max_aux_count':max_aux,'trials':trials})
    acceptable=[v for v in variants if v['all_four_correct_native_carriers']]
    fully_isolated=[v for v in acceptable if v['max_aux_count']==0]
    return {'objective':'G-052','family':'G050 original 9 wires with 7 selectable initial cuts',
            'cut_indices':maskable,'screen_count':len(variants),'full_truth_count':len(acceptable),
            'fully_free_aux_carrier_count':len(fully_isolated),
            'good_variants':acceptable,'all_variants':variants,
            'runtime_host_mutations':0}
if __name__=='__main__':
    d=experiment()
    with open('g052_sender_screen.json','w') as f:json.dump(d,f,indent=2,sort_keys=True)
    print(json.dumps({k:d[k] for k in ['screen_count','full_truth_count','fully_free_aux_carrier_count']}))
