"""Report retained G-203 evidence. Does not regenerate the experiment."""
from g203_research import *
def run():
    z=read('g203_evidence.json');a=read('g203_audit.json');g=z['growth'];v=z['variants'];print('G-203 retained evidence');print('growth',len(g),sum(len(r['trace']) for r in g),Counter(r['status'] for r in g));print('motifs',len({x['motif'] for r in g for x in r['runs']}),'runs',sum(len(r['runs']) for r in g),'roots',sum(bool(r['runs']) for r in g));print('packing',sum(x['occurrences'] for x in a['packing']),sum(x['disjoint'] for x in a['packing']))
    for group in ('motif_preserved','motif_changed'):
        rs=[r for r in v if r['group']==group];events=[s for r in rs for s in r['splits']];print(group,len(rs),sum(len(r['trace']) for r in rs),'splits',len(events),'persistent events',sum(any(z['branches'][b]['status'] in PERSIST for b in s['branches']) for s in events))
    print('capacity',len(z['initial_capacity']),len(z['capacity']),'new',[(r['node'],r['capacity']) for r in a['capacity']]);print('graph',z['final']);print('audit',a['stats']);print('shared',[(r['source'],r['target'],r['continuation_steps']) for r in read('g203_shared.json')]);print('No productive cycle found.')
if __name__=='__main__':run()
