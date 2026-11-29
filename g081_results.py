from g081_handoff import *
from g081_chain import audit_chain
from g080_encodings import delta_probe,audit as two_audit
from g077_synthesis import calibration
from g076_boundary import audit as baseline_audit

def main():
    files=['g081_search3.json','g081_search5.json','g081_search7.json','g081_two_role.json'];summaries={f:json.loads((ROOT/f).read_text())['summary'] for f in files}
    total=Counter()
    for c in summaries.values():total.update(c)
    data=dict(summaries=summaries,total=dict(total),chain=[audit_chain(n,limit=10000) for n in (1,2,3,4,5,8)],delta_probe=delta_probe(),delta_early=delta_probe(True),calibration=two_audit(calibration()),baseline=[baseline_audit(n) for n in (1,2,4,8,16)])
    (ROOT/'g081_results.json').write_text(json.dumps(data,separators=(',',':'))+'\n');print(total);print([(a['n'],a['counts'],a['states']) for a in data['baseline']])
if __name__=='__main__':main()
