"""Independent G-025 verifier: recompute cohorts, replay histories, audit sources."""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from genesis_kernel import digest
from g024_verify import replay
from g025_interface import experiment,archive,mixed_symbol_mutation_search
from g025_codec import screen

ROOT=Path(__file__).resolve().parent
EXPECTED_KERNEL='67ae1afcbac32ca8d6422c95c331dfda5bba367cda8d6d4cfd2b85b9cec1ace2'

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def source():
    expected=json.loads((ROOT/'SOURCE_INTEGRITY_0_24.json').read_text())
    for name,h in expected['python_sha256'].items():
        if sha(ROOT/name)!=h:raise AssertionError('Inherited source changed: '+name)
    if sha(ROOT/'genesis_kernel.py')!=EXPECTED_KERNEL:raise AssertionError('Kernel changed')
    return {'verified':True,'inherited_python_files':len(expected['python_sha256']),'kernel_hash':EXPECTED_KERNEL}

def history():
    old=json.loads((ROOT/'g025_archive.json').read_text())
    fresh=archive()
    if old!=fresh:raise AssertionError('G025 archive differs on reconstruction')
    counts=[]
    for one in old['witnesses']:
        data=replay(one['history'])
        counts.append({'name':one['name'],'events':data['events'],'native_rewrites':data['native_rewrites']})
    return {'verified':True,'histories':len(counts),'events':sum(x['events'] for x in counts),'cases':counts}

def report(full=False):
    r=json.loads((ROOT/'g025_report.json').read_text())
    if full:
        f=experiment(4000,4000)
        if r!=json.loads(json.dumps(f)):raise AssertionError('G025 main report recomputation mismatches')
        for label,seed,gate in [('gamma',4500000,'gamma'),('delta',5500000,'delta')]:
            old=json.loads((ROOT/('g025_types_'+label+'.json')).read_text())
            fresh=mixed_symbol_mutation_search(count=6000,seed=seed,initial_gate=gate)
            if old!=json.loads(json.dumps(fresh)):raise AssertionError('G025 type search mismatch: '+label)
        saved=json.loads((ROOT/'g025_codec.json').read_text());new=screen()
        if saved!=json.loads(json.dumps(new)):raise AssertionError('G025 codec report mismatch')
    else:
        saved=json.loads((ROOT/'g025_codec.json').read_text())
    assert r['baseline']['trials']==512 and r['baseline']['successes']==4
    assert r['four_bit_programming']['successes']==16 and r['four_bit_programming']['trials']==256
    assert not (r['local_mutations']['both_ready'] or r['holdout_mutations']['both_ready'])
    assert saved['native_readout_decoders']==saved['two_port_decoders']==0
    return {'verified':True,'recomputed':full,'g024_baseline_successes':4,'four_bit_successes':16,
            'codec_cases':saved['tested'],'codec_binary_decoders':saved['two_port_decoders'],
            'local_valid_mutations':r['local_mutations']['valid_mutations'],
            'holdout_valid_mutations':r['holdout_mutations']['valid_mutations']}

def manifest():
    saved=json.loads((ROOT/'G025_FILE_MANIFEST.json').read_text())
    for file,h in saved['sha256'].items():
        if sha(ROOT/file)!=h:raise AssertionError('Package checksum mismatch: '+file)
    return {'verified':True,'files_checked':len(saved['sha256'])}

def main():
    p=argparse.ArgumentParser();p.add_argument('--full',action='store_true');p.add_argument('--manifest',action='store_true');args=p.parse_args()
    out={'source':source(),'archive':history(),'report':report(args.full)}
    if args.manifest:out['manifest']=manifest()
    print(json.dumps(out,sort_keys=True,indent=2))

if __name__=='__main__':main()
