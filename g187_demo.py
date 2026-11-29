import argparse
from g187_audit import *
def demo(full=False):
    rows=read('g187_coupling.json')['rows'];audit=read('g187_audit.json');total=0
    for r,a in zip(rows,audit['continuations']):
        total+=verify_coupling(r);u=Universe.from_state(r['final'])
        for p in a['trace']:u.rewrite(*p)
        assert u.state()==a['final'];assert mapping(Universe.from_state(r['baseline']),component(u,set(a['parent'])))
        assert a['daughter_steps']==128*len(r['outputs']);assert not free(u)
    orig=read('g186_transducer.json')['rows']+read('g186_hereditary.json')['rows']
    for i,(r,a) in enumerate(zip(orig,audit['sterile'])):assert sterile(r,187300+i)==a
    if full:assert norm(run())==audit # regenerate audit, not coupling generation
    return dict(trials=len(rows),outputs=sum(len(r['outputs']) for r in rows),output_agents=sum(len(x) for r in rows for x in r['outputs']),construction_steps=total,daughter_steps=sum(a['daughter_steps'] for a in audit['continuations']),subsequent_emitter_steps=sum(a['parent_steps'] for a in audit['continuations']),sterile_controls=len(orig),sterile_cycle_events=sum(a['events'] for a in audit['sterile']),sterile_residual_events=sum(a['residual'] for a in audit['sterile']),augmented_parent_returns=0)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');print(json.dumps(demo(p.parse_args().full),indent=2))
