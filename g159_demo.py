"""Portable direct replay of one inverse-graft control and its exact ledger."""
from g159_search import *
from g143_guard import same
from g159_ledger_controls import embed

def demo():
    D=clone(load('g136_cores.json')['rows'][2]['min_state']);r=next(r for r in load('g159_ledger_controls.json')['rows'] if len(clone(r['smaller']).wires)==3*len(clone(r['smaller']).agents));q=clone(r['smaller']);v=clone(r['root']);O=set(r['donor_ids']);before=v.state();ledger=collections.Counter();peak=len(v.agents);d=sub(clone(r['final']),O)
    for p in r['trace']:
        ledger[v.rewrite(*p)]+=1;peak=max(peak,len(v.agents))
    assert v.state()==r['final'];assert len(components(v))==2;assert set(d.agents)==O;assert mapping(D,d);parent=sub(v,set(v.agents)-O);assert mapping(clone(before),parent) is None;assert not embed(D,parent);assert ledger=={'delta-delta':2,'gamma-delta':8}
    for p in r['smaller_trace']:q.rewrite(*p)
    assert same(q,clone(r['bypass_final']));assert mapping(q,parent)
    return dict(smaller_initial=r['initial'],donor_bearing_initial=len(clone(before).agents),remaining_final=len(parent.agents),daughter=len(O),daughter_recurrent_ceiling=52,ledger=dict(ledger),closure_step=r['closure_step'],peak=peak,one_cut_embeddings=0,returning_parent=False,search_marked_precursors=len(load('g159_search.json')['cases']))
if __name__=='__main__':print(json.dumps(demo(),indent=2))
