"""Generate compact public CSV extracts from archived G053 JSON witnesses."""
from pathlib import Path
import csv,json
ROOT=Path(__file__).resolve().parent

def export():
    data=json.loads((ROOT/'g053_results.json').read_text())
    p=ROOT/'g053_truth_table.csv'
    with p.open('w',newline='') as f:
        cols=['receiver_variant','word','symbol','initial_readout','terminal_peer_port',
              'terminal_peer_native_born','native_rewrites','counterfactual_rewrites',
              'native_observation_equals_counterfactual','native_host_disconnects',
              'counterfactual_host_disconnects']
        writer=csv.DictWriter(f,fieldnames=cols);writer.writeheader()
        for v in ('A','B'):
            for w in ('GG','GD','DG','DD'):
                a=data['native_witnesses'][v][w]['native'];b=data['native_witnesses'][v][w]['sever']
                writer.writerow({'receiver_variant':v,'word':w,
                                 'symbol':a['terminal_observation']['symbol'],
                                 'initial_readout':a['initial_observation']['symbol'],
                                 'terminal_peer_port':a['terminal_observation']['peer_port'],
                                 'terminal_peer_native_born':a['terminal_peer_native_born'],
                                 'native_rewrites':a['native_rewrites'],
                                 'counterfactual_rewrites':b['native_rewrites'],
                                 'native_observation_equals_counterfactual':a['terminal_observation']==b['terminal_observation'],
                                 'native_host_disconnects':a['runtime_host_disconnections'],
                                 'counterfactual_host_disconnects':b['runtime_host_disconnections']})
    p2=ROOT/'g053_context_table.csv'
    with p2.open('w',newline='') as f:
        cols=['receiver_variant','context','word','native_symbol','counterfactual_symbol',
              'exact_match','canonical_native','canonical_counterfactual',
              'native_rewrites','counterfactual_rewrites']
        writer=csv.DictWriter(f,fieldnames=cols);writer.writeheader()
        for v in ('A','B'):
            for c in sorted(data['initial_context_experiments'][v]):
                for w in ('GG','GD','DG','DD'):
                    r=data['initial_context_experiments'][v][c][w]
                    writer.writerow({'receiver_variant':v,'context':c,'word':w,
                                     'native_symbol':r['native'].get('symbol',''),
                                     'counterfactual_symbol':r['counterfactual'].get('symbol',''),
                                     'exact_match':r['same_exact_observation'],
                                     'canonical_native':r['native_matches_canonical'],
                                     'canonical_counterfactual':r['counterfactual_matches_canonical'],
                                     'native_rewrites':r['native_rewrites'],
                                     'counterfactual_rewrites':r['severance_rewrites']})
    return p,p2
if __name__=='__main__':
    print([str(x) for x in export()])
