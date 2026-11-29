"""Read-only G-204 evidence summary."""
from g204_research import read,collections

def main():
    z=read('g204_evidence.json');r=z['rows'];a=read('g204_audit.json')['stats'];print('G-204: motif interface extraction and causal module functionality');print('source trunks',len({x['source_root'] for x in r}),'occurrences',len(r),'motifs',len({x['motif'] for x in r}));print('active motif codes',len({x['motif'] for x in r if x['passive'][0]['trace']}));print('passive contexts',a['passive_contexts'],'passive steps',a['passive_steps'],'projection checks',sum(p['checks'] for x in r for p in x['passive']));print('active contexts',dict(collections.Counter(x['active']['status'] for x in r)),'steps',a['active_steps'],'original cap interactions',sum(x['active']['initial_cap_interactions'] for x in r));print('copy trials',len(z['replication']),'outputs',sum(len(x['outputs']) for x in z['replication']),'construction steps',a['construction_steps'],'copy operation steps',a['copy_operation_steps']);print('newborn agents',sum(x['construction']['n']*len(x['outputs']) for x in z['replication']));print('audit',a);print('No autonomous reproductive closure demonstrated.')
if __name__=='__main__':main()
